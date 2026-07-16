import uuid
from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any, Self

from sqlalchemy import UUID, DateTime, Enum, Float, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.db import Base
from src.schemas import Currency, PaymentDTO, PaymentInDTO, PaymentStatus


class PaymentModel(Base):
    __tablename__ = 'payment'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Float(asdecimal=True), nullable=False)
    currency: Mapped[Currency] = mapped_column(Enum(Currency), nullable=False)
    description: Mapped[str] = mapped_column(String(), nullable=False)
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), nullable=False)
    idempotency_key: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, nullable=False
    )
    webhook: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @classmethod
    def factory(cls, payment: PaymentInDTO, idempotency_key: uuid.UUID) -> Self:
        return cls(
            id=uuid.uuid4(),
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

    def to_dto(self) -> PaymentDTO:
        return PaymentDTO(
            id=self.id,
            amount=self.amount,
            currency=self.currency,
            description=self.description,
            meta=self.meta,
            status=self.status,
            idempotency_key=self.idempotency_key,
            webhook=self.webhook,
            created_at=self.created_at,
            processed_at=self.processed_at,
        )


class OutboxStatus(StrEnum):
    PENDING = 'PENDING'
    SENT = 'SENT'


class OutboxModel(Base):
    __tablename__ = 'outbox'

    message_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    queue: Mapped[str] = mapped_column(String, nullable=False)
    headers: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    body: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[OutboxStatus] = mapped_column(Enum(OutboxStatus), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @classmethod
    def factory(cls, queue: str, headers: dict[str, Any], body: Any) -> Self:
        return cls(
            message_id=uuid.uuid4(),
            queue=queue,
            headers=headers,
            body=body,
            status=OutboxStatus.PENDING,
            created_at=datetime.now(UTC),
            published_at=None,
        )
