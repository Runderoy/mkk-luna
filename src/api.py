from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, FastAPI, Header, HTTPException
from starlette.responses import JSONResponse
from starlette.status import HTTP_404_NOT_FOUND, HTTP_409_CONFLICT

from src.errors import PaymentAlreadyExistsError, PaymentNotFoundError
from src.schemas import PaymentDTO, PaymentInDTO
from src.services import payment_service

api = APIRouter(prefix='/api/v1')

app = FastAPI()
app.include_router(api)


@api.get('/payments/{payment_id}')
async def get_payment(payment_id: UUID) -> PaymentDTO:
    try:
        return await payment_service.get_payment(payment_id)
    except PaymentNotFoundError as e:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail=str(e)) from e


@api.post('/payments')
async def add_payment(
    payment: PaymentInDTO, idempotency_key: Annotated[UUID, Header(alias='X-Idempotency-Key')]
) -> JSONResponse:
    try:
        new_payment = await payment_service.add_payment(
            payment=payment, idempotency_key=idempotency_key
        )
        return JSONResponse(
            content={
                'payment_id': str(new_payment.id),
                'status': new_payment.status,
                'created_at': str(new_payment.created_at),
            },
            status_code=202,
        )
    except PaymentAlreadyExistsError as e:
        raise HTTPException(status_code=HTTP_409_CONFLICT, detail=str(e)) from e
