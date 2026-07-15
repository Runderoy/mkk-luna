from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select

from src.broker import broker
from src.db import session_factory
from src.errors import PaymentAlreadyExistsError, PaymentNotFoundError, PaymentProcessingError
from src.gateway import DummyPaymentGateway, PaymentGateway
from src.models import PaymentModel
from src.schemas import PaymentDTO, PaymentInDTO
from src.types import PaymentStatus


class PaymentService:
    def __init__(self, payment_gateway: PaymentGateway):
        self.session_factory = session_factory
        self.broker = broker
        self.payment_gateway = payment_gateway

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
            await session.commit()
        await self.broker.publish(str(new_payment.id), 'payments.new')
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
        # TODO: send webhook


payment_service = PaymentService(payment_gateway=DummyPaymentGateway())
