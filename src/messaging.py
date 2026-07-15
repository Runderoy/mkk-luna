from uuid import UUID

from faststream.rabbit import RabbitRouter

from src.errors import PaymentNotFoundError
from src.services import payment_service

router = RabbitRouter()


@router.subscriber('payments.new')
async def process_payment(payment_id: UUID) -> None:
    try:
        await payment_service.process_payment(payment_id)
    except PaymentNotFoundError:
        return
