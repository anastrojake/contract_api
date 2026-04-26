import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes.contract import router as contract_router
from app.api.routes.health import router as health_router
from app.core.exceptions import (CancellationWindowExpired,
                                 ContractLockConflict, ContractNotFound,
                                 NoRefundableAmount, ReprocessInvalid)

app = FastAPI()

app.include_router(contract_router)
app.include_router(health_router)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id

    response = await call_next(request)

    # ✅ devolve o request_id
    response.headers["X-Request-ID"] = request_id

    return response


@app.exception_handler(ContractNotFound)
async def handle_not_found(request: Request, exc: ContractNotFound):
    return JSONResponse(
        status_code=404,
        content={"detail": "Contract not found"},
    )


@app.exception_handler(CancellationWindowExpired)
async def handle_expired(request: Request, exc: CancellationWindowExpired):
    return JSONResponse(
        status_code=422,
        content={"detail": "Cancellation window expired"},
    )


@app.exception_handler(NoRefundableAmount)
async def handle_no_refund(request: Request, exc: NoRefundableAmount):
    return JSONResponse(
        status_code=422,
        content={"detail": "No refundable amount"},
    )


@app.exception_handler(ContractLockConflict)
async def handle_lock(request: Request, exc: ContractLockConflict):
    return JSONResponse(
        status_code=409,
        content={"detail": "Another request is processing this contract"},
    )

@app.exception_handler(ReprocessInvalid)
async def handle_lock(request: Request, exc: ContractLockConflict):
    return JSONResponse(
        status_code=422,
        content={"detail": "Reprocess invalid"},
    )