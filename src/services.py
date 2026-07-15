from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select

from src.db import session_factory
from src.errors import PaymentAlreadyExistsError, PaymentNotFoundError
from src.models import PaymentModel
from src.schemas import PaymentDTO, PaymentInDTO
from src.types import PaymentStatus


class PaymentService:
    def __init__(self):
        self.session_factory = session_factory

    async def get_payment(self, payment_id: UUID) -> PaymentDTO:
        async with self.session_factory() as session:
            instance = await session.get(PaymentModel, payment_id)
            if instance is None:
                raise PaymentNotFoundError(payment_id)
            payment = PaymentDTO(
                id=instance.id,
                amount=instance.amount,
                currency=instance.currency,
                description=instance.description,
                meta=instance.meta,
                status=instance.status,
                idempotency_key=instance.idempotency_key,
                webhook=instance.webhook,
                created_at=instance.created_at,
                processed_at=instance.processed_at,
            )
            return payment

    async def add_payment(self, payment: PaymentInDTO, idempotency_key: UUID) -> PaymentDTO:
        async with self.session_factory() as session:
            existing_payment = (
                await session.execute(
                    select(PaymentModel.id).where(PaymentModel.idempotency_key == idempotency_key)
                )
            ).scalar_one_or_none()
            if existing_payment is not None:
                raise PaymentAlreadyExistsError
            instance = PaymentModel(
                id=uuid4(),
                amount=payment.amount,
                currency=payment.currency,
                description=payment.description,
                meta=payment.meta,
                status=PaymentStatus.PENDING,
                idempotency_key=idempotency_key,
                webhook=payment.webhook,
                created_at=datetime.now(UTC),
                processed_at=None,
            )
            session.add(instance)
            new_payment = PaymentDTO(
                id=instance.id,
                amount=instance.amount,
                currency=instance.currency,
                description=instance.description,
                meta=instance.meta,
                status=instance.status,
                idempotency_key=instance.idempotency_key,
                webhook=instance.webhook,
                created_at=instance.created_at,
                processed_at=instance.processed_at,
            )
            await session.commit()
        return new_payment


payment_service = PaymentService()
