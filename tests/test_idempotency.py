from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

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
async def test_cancel_contract_idempotent(service):
    contract_id = uuid4()
    idempotency_key = "same-key"

    service.cancel_repository.create_cancel_request.side_effect = IntegrityError(
        "stmt", "params", "orig"
    )

    existing_request = AsyncMock()
    service.cancel_repository.get_by_idempotency_key.return_value = existing_request

    with patch("app.services.contract_service.RedisLock", return_value=FakeLock()):
        result = await service.cancel_contract(
            contract_id,
            idempotency_key,
            REQUEST_ID,
        )

    service.repository.get_by_id_for_update.assert_not_called()

    service.cancel_repository.get_by_idempotency_key.assert_called_once_with(
        idempotency_key
    )

    assert result == existing_request
