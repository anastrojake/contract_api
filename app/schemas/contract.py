from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ContractCreate(BaseModel):
    amount: Decimal
    refundable_amount: Decimal


class ContractResponse(BaseModel):
    id: UUID
    amount: Decimal
    refundable_amount: Decimal
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
