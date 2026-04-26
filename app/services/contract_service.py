from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (CancellationWindowExpired, ContractNotFound,
                                 NoRefundableAmount, ReprocessInvalid)
from app.core.logger import logger
from app.core.redis_lock import RedisLock
from app.models.cancel_request import CancelRequest, CancelRequestStatus
from app.models.contract import Contract, ContractStatus
from app.repositories.cancel_repository import CancelRepository
from app.repositories.contract_repository import ContractRepository
from app.schemas.contract import ContractCreate


class ContractService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ContractRepository(db)
        self.cancel_repository = CancelRepository(db)

    async def create_contract(
        self,
        data: ContractCreate,
        request_id: str,
    ) -> Contract:
        logger.info(
            "contract.create.started",
            extra={
                "request_id": request_id,
                "amount": str(data.amount),
            },
        )

        contract = await self.repository.create_contract(
            amount=data.amount,
            refundable_amount=data.refundable_amount,
        )

        await self.db.commit()
        await self.db.refresh(contract)

        logger.info(
            "contract.create.success",
            extra={
                "request_id": request_id,
                "contract_id": str(contract.id),
            },
        )

        return contract

    async def get_contract(
        self,
        contract_id: UUID,
        request_id: str,
    ) -> Contract | None:
        logger.info(
            "contract.get",
            extra={
                "request_id": request_id,
                "contract_id": str(contract_id),
            },
        )
        return await self.repository.get_by_id(contract_id)

    async def cancel_contract(
        self,
        contract_id: UUID,
        idempotency_key: str,
        request_id: str,
    ) -> CancelRequest:

        logger.info(
            "contract.cancel.started",
            extra={
                "request_id": request_id,
                "contract_id": str(contract_id),
                "idempotency_key": idempotency_key,
            },
        )

        async with RedisLock(f"lock:contract:{contract_id}", request_id=request_id):

            try:
                cancel_req = await self.cancel_repository.create_cancel_request(
                    contract_id=contract_id,
                    idempotency_key=idempotency_key,
                )

                await self.db.flush()

            except IntegrityError:
                await self.db.rollback()

                logger.info(
                    "contract.cancel.idempotent_hit",
                    extra={
                        "request_id": request_id,
                        "contract_id": str(contract_id),
                    },
                )

                existing_request = await self.cancel_repository.get_by_idempotency_key(
                    idempotency_key
                )

                return existing_request

            contract = await self.repository.get_by_id_for_update(contract_id)

            if not contract:
                logger.warning(
                    "contract.not_found",
                    extra={
                        "request_id": request_id,
                        "contract_id": str(contract_id),
                    },
                )
                raise ContractNotFound()

            if contract.status == ContractStatus.CANCELLED:
                logger.info(
                    "contract.already_cancelled",
                    extra={
                        "request_id": request_id,
                        "contract_id": str(contract_id),
                    },
                )

                await self.cancel_repository.update_status(
                    cancel_req, CancelRequestStatus.SUCCESS
                )

                await self.db.commit()
                await self.db.refresh(cancel_req)

                cancel_req.message = "Contract already cancelled"

                return cancel_req

            if contract.created_at < (datetime.now(timezone.utc) - timedelta(days=7)):
                logger.warning(
                    "contract.cancel.window_expired",
                    extra={
                        "request_id": request_id,
                        "contract_id": str(contract_id),
                    },
                )
                raise CancellationWindowExpired()

            if contract.refundable_amount <= 0:
                logger.warning(
                    "contract.no_refund",
                    extra={
                        "request_id": request_id,
                        "contract_id": str(contract_id),
                    },
                )
                raise NoRefundableAmount()

            contract.status = ContractStatus.CANCELLED

            await self.cancel_repository.update_status(
                cancel_req, CancelRequestStatus.SUCCESS
            )

            await self.db.commit()

            await self.db.refresh(cancel_req)
            await self.db.refresh(contract)

            logger.info(
                "contract.cancel.success",
                extra={
                    "request_id": request_id,
                    "contract_id": str(contract_id),
                },
            )

            return cancel_req

    async def reprocess_contract(
        self,
        contract_id: UUID,
        request_id: str,
    ) -> Contract:

        logger.info(
            "contract.reprocess.started",
            extra={
                "request_id": request_id,
                "contract_id": str(contract_id),
            },
        )

        contract = await self.repository.get_stuck_processing_contract(contract_id)

        if not contract:
            logger.warning(
                "contract.reprocess.invalid",
                extra={
                    "request_id": request_id,
                    "contract_id": str(contract_id),
                },
            )
            raise ReprocessInvalid()

        contract.status = ContractStatus.CREATED

        await self.db.commit()
        await self.db.refresh(contract)

        logger.info(
            "contract.reprocess.success",
            extra={
                "request_id": request_id,
                "contract_id": str(contract_id),
            },
        )

        return contract
