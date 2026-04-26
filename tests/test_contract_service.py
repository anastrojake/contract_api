from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from app.core.exceptions import (CancellationWindowExpired, ContractNotFound,
                                 NoRefundableAmount)
from app.models.contract import ContractStatus
from app.services.contract_service import ContractService

REQUEST_ID = "test-request-id"


@pytest.fixture
def service():
    db = AsyncMock()

    service = ContractService(db)

    service.repository = AsyncMock()
    service.cancel_repository = AsyncMock()

    return service


class FakeLock:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        pass


@pytest.mark.asyncio
async def test_cancel_contract_success(service):
    contract_id = uuid4()

    contract = AsyncMock()
    contract.id = contract_id
    contract.status = ContractStatus.CREATED
    contract.refundable_amount = 1000
    contract.created_at = datetime.now(timezone.utc)

    cancel_req = AsyncMock()

    service.repository.get_by_id_for_update.return_value = contract
    service.cancel_repository.create_cancel_request.return_value = cancel_req

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        result = await service.cancel_contract(
            contract_id,
            "key-1",
            REQUEST_ID,
        )

    assert result == cancel_req
    assert contract.status == ContractStatus.CANCELLED


@pytest.mark.asyncio
async def test_cancel_contract_already_cancelled(service):
    contract_id = uuid4()

    contract = AsyncMock()
    contract.status = ContractStatus.CANCELLED

    cancel_req = AsyncMock()

    service.repository.get_by_id_for_update.return_value = contract
    service.cancel_repository.create_cancel_request.return_value = cancel_req

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        result = await service.cancel_contract(
            contract_id,
            "key-1",
            REQUEST_ID,
        )

    assert result.message == "Contract already cancelled"


@pytest.mark.asyncio
async def test_cancel_contract_expired(service):
    contract_id = uuid4()

    contract = AsyncMock()
    contract.status = ContractStatus.CREATED
    contract.refundable_amount = 1000
    contract.created_at = datetime.now(timezone.utc) - timedelta(days=10)

    service.repository.get_by_id_for_update.return_value = contract
    service.cancel_repository.create_cancel_request.return_value = AsyncMock()

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        with pytest.raises(CancellationWindowExpired):
            await service.cancel_contract(
                contract_id,
                "key-1",
                REQUEST_ID,
            )


@pytest.mark.asyncio
async def test_cancel_contract_no_refund(service):
    contract_id = uuid4()

    contract = AsyncMock()
    contract.status = ContractStatus.CREATED
    contract.refundable_amount = 0
    contract.created_at = datetime.now(timezone.utc)

    service.repository.get_by_id_for_update.return_value = contract
    service.cancel_repository.create_cancel_request.return_value = AsyncMock()

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        with pytest.raises(NoRefundableAmount):
            await service.cancel_contract(
                contract_id,
                "key-1",
                REQUEST_ID,
            )


@pytest.mark.asyncio
async def test_cancel_contract_not_found(service):
    service.repository.get_by_id_for_update.return_value = None

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        with pytest.raises(ContractNotFound):
            await service.cancel_contract(
                uuid4(),
                "key-1",
                REQUEST_ID,
            )
