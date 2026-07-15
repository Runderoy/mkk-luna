from uuid import UUID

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
            instance = PaymentModel.create(payment, idempotency_key)
            session.add(instance)
            new_payment = instance.to_dto()
            await session.commit()
        return new_payment


payment_service = PaymentService()
