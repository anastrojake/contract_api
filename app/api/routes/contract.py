from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.cancel import CancelRequestResponse
from app.schemas.contract import ContractCreate, ContractResponse
from app.services.contract_service import ContractService

router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"],
)


def get_contract_service(
    db: AsyncSession = Depends(get_db),
) -> ContractService:
    return ContractService(db)


@router.post(
    "",
    response_model=ContractResponse,
)
async def create_contract(
    request: Request,
    data: ContractCreate,
    service: ContractService = Depends(get_contract_service),
):
    return await service.create_contract(
        data,
        request_id=request.state.request_id,
    )


@router.post(
    "/{contract_id}/cancel",
    response_model=CancelRequestResponse,
)
async def cancel_contract(
    request: Request,
    contract_id: UUID,
    idempotency_key: str = Header(...),
    service: ContractService = Depends(get_contract_service),
):
    return await service.cancel_contract(
        contract_id,
        idempotency_key,
        request_id=request.state.request_id,
    )


@router.post(
    "/{contract_id}/reprocess",
    response_model=ContractResponse,
)
async def reprocess_contract(
    request: Request,
    contract_id: UUID,
    service: ContractService = Depends(get_contract_service),
):
    return await service.reprocess_contract(
        contract_id,
        request_id=request.state.request_id,
    )
