from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cancel_request import CancelRequest


class CancelRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_idempotency_key(
        self, idempotency_key: str
    ) -> CancelRequest | None:
        query = select(CancelRequest).where(
            CancelRequest.idempotency_key == idempotency_key
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def create_cancel_request(
        self,
        contract_id: UUID,
        idempotency_key: str,
    ) -> CancelRequest:

        cancel_request = CancelRequest(
            contract_id=contract_id,
            idempotency_key=idempotency_key,
        )

        self.db.add(cancel_request)

        return cancel_request

    async def update_status(
        self,
        cancel_request: CancelRequest,
        status,
    ):
        cancel_request.status = status
        return cancel_request
