import enum
import uuid

from sqlalchemy import Column, DateTime, Enum, Index, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.database import Base


class ContractStatus(str, enum.Enum):
    CREATED = "CREATED"
    PROCESSING = "PROCESSING"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    amount = Column(
        Numeric,
        nullable=False,
    )

    refundable_amount = Column(
        Numeric,
        nullable=False,
    )

    status = Column(
        Enum(ContractStatus),
        nullable=False,
        default=ContractStatus.CREATED,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (Index("ix_contract_status_updated", "status", "updated_at"),)
