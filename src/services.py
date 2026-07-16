from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select

from src.db import session_factory
from src.errors import (
    PaymentAlreadyExistsError,
    PaymentNotFoundError,
    PaymentProcessingError,
    PaymentWebhookSendingError,
)
from src.gateway import DummyPaymentGateway, PaymentGateway
from src.http import DummyHTTPClient, HTTPClient, Request
from src.models import OutboxModel, PaymentModel
from src.schemas import PaymentDTO, PaymentInDTO, PaymentStatus


class PaymentService:
    def __init__(self, payment_gateway: PaymentGateway, http_client: HTTPClient):
        self.session_factory = session_factory
        self.payment_gateway = payment_gateway
        self.http_client = http_client

    async def get_payment(self, payment_id: UUID) -> PaymentDTO:
        async with self.session_factory() as session:
            instance = await session.get(PaymentModel, payment_id)
            if instance is None:
                raise PaymentNotFoundError(payment_id)
            return instance.to_dto()

    async def add_payment(self, payment: PaymentInDTO, idempotency_key: UUID) -> PaymentDTO:
        async with self.session_factory() as session:
            existing_payment = (
                await session.execute(
                    select(PaymentModel.id).where(PaymentModel.idempotency_key == idempotency_key)
                )
            ).scalar_one_or_none()
            if existing_payment is not None:
                raise PaymentAlreadyExistsError
            instance = PaymentModel.factory(payment, idempotency_key)
            session.add(instance)
            new_payment = instance.to_dto()
            session.add(
                OutboxModel.factory(queue='payments.new', headers={}, body=str(new_payment.id))
            )
            await session.commit()
        return new_payment

    async def process_payment(self, payment_id: UUID) -> None:
        async with self.session_factory() as session:
            instance = await session.get(PaymentModel, payment_id)
            if instance is None:
                raise PaymentNotFoundError(payment_id)
            payment = instance.to_dto()
            is_success = await self.payment_gateway.process(payment)
            if is_success is False:
                raise PaymentProcessingError(payment.id)
            instance.status = PaymentStatus.SUCCEEDED
            instance.processed_at = datetime.now(UTC)
            await session.commit()
        response = await self.http_client.request(
            Request(
                url=payment.webhook,
                method='POST',
                headers={},
                body={
                    'event': 'payment.processed',
                    'payment_id': payment.id,
                    'amount': payment.amount,
                    'currency': payment.currency,
                    'processed_at': payment.processed_at,
                },
                params={},
            )
        )
        if response.status < 400:
            raise PaymentWebhookSendingError(payment_id=payment.id, webhook=payment.webhook)


payment_service = PaymentService(
    payment_gateway=DummyPaymentGateway(), http_client=DummyHTTPClient()
)
