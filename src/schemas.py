from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel

from src.types import Currency, PaymentStatus


class PaymentInDTO(BaseModel):
    amount: Decimal
    currency: Currency
    description: str
    meta: dict[str, Any]
    webhook: str


class PaymentDTO(BaseModel):
    id: UUID
    amount: Decimal
    currency: Currency
    description: str
    meta: dict[str, Any]
    status: PaymentStatus
    idempotency_key: UUID
    webhook: str
    created_at: datetime
    processed_at: datetime | None
