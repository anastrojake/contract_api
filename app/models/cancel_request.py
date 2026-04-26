import enum
import uuid

from sqlalchemy import (Column, DateTime, Enum, ForeignKey, String,
                        UniqueConstraint)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.database import Base


class CancelRequestStatus(str, enum.Enum):
    PROCESSING = "PROCESSING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class CancelRequest(Base):
    __tablename__ = "cancel_requests"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    contract_id = Column(
        UUID(as_uuid=True),
        ForeignKey("contracts.id"),
        nullable=False,
        index=True,
    )

    idempotency_key = Column(
        String,
        nullable=False,
    )

    status = Column(
        Enum(CancelRequestStatus),
        nullable=False,
        default=CancelRequestStatus.PROCESSING,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "idempotency_key",
            name="uq_idempotency_key",
        ),
    )
