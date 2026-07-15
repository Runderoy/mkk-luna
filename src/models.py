import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import UUID, DateTime, Enum, Float, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.db import Base
from src.types import Currency, PaymentStatus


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
