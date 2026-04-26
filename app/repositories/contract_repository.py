from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contract import Contract, ContractStatus


class ContractRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_contract(
        self,
        amount: Decimal,
        refundable_amount: Decimal,
    ) -> Contract:
        contract = Contract(
            amount=amount,
            refundable_amount=refundable_amount,
        )
        self.db.add(contract)
        return contract

    async def get_by_id(
        self,
        contract_id: UUID,
    ) -> Contract | None:
        query = select(Contract).where(
            Contract.id == contract_id,
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_id_for_update(
        self,
        contract_id: UUID,
    ) -> Contract | None:
        query = select(Contract).where(Contract.id == contract_id).with_for_update()
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_stuck_processing_contract(
        self,
        contract_id: UUID,
    ) -> Contract | None:
        five_minutes_ago = datetime.now(timezone.utc) - timedelta(minutes=5)

        stmt = (
            select(Contract)
            .where(
                Contract.id == contract_id,
                Contract.status == ContractStatus.PROCESSING,
                Contract.updated_at < five_minutes_ago,
            )
            .with_for_update()
        )

        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
