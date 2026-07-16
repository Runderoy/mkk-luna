import asyncio
from uuid import UUID

from faststream.rabbit import RabbitRouter

from src.broker import broker
from src.errors import PaymentNotFoundError, PaymentProcessingError, PaymentWebhookSendingError
from src.services import payment_service

PAYMENT_PROCESSING_ATTEMPTS = 3
PAYMENT_PROCESSING_RETRY_DELAY = 2

router = RabbitRouter()


@router.subscriber('payments.new')
async def process_payment(payment_id: UUID) -> None:
    for attempt in range(PAYMENT_PROCESSING_ATTEMPTS):
        try:
            await payment_service.process_payment(payment_id)
        except PaymentNotFoundError:
            return
        except PaymentProcessingError, PaymentWebhookSendingError:
            await asyncio.sleep(PAYMENT_PROCESSING_RETRY_DELAY * (attempt**2))
    else:
        await broker.publish(str(payment_id), 'payments.dlq')
