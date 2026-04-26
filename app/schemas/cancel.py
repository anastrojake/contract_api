from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.cancel_request import CancelRequestStatus


class CancelRequestResponse(BaseModel):

    id: UUID
    contract_id: UUID
    idempotency_key: str
    status: CancelRequestStatus
    created_at: datetime

    message: str | None = None

    model_config = ConfigDict(from_attributes=True)
