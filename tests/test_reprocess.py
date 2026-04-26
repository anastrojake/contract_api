from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.core.exceptions import ReprocessInvalid
from app.models.contract import ContractStatus
from app.services.contract_service import ContractService

REQUEST_ID = "test-request-id"


@pytest.fixture
def service():
    db = AsyncMock()

    service = ContractService(db)
    service.repository = AsyncMock()

    return service


@pytest.mark.asyncio
async def test_reprocess_contract_success(service):
    contract_id = uuid4()

    contract = AsyncMock()
    contract.id = contract_id
    contract.status = ContractStatus.PROCESSING

    service.repository.get_stuck_processing_contract.return_value = contract

    result = await service.reprocess_contract(contract_id, REQUEST_ID)

    assert result == contract
    assert contract.status == ContractStatus.CREATED


@pytest.mark.asyncio
async def test_reprocess_contract_invalid(service):
    contract_id = uuid4()

    service.repository.get_stuck_processing_contract.return_value = None

    with pytest.raises(ReprocessInvalid):
        await service.reprocess_contract(contract_id, REQUEST_ID)
