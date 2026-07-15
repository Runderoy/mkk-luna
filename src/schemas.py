from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class Currency(StrEnum):
    RUB = 'RUB'
    USD = 'USD'
    EUR = 'EUR'


class PaymentStatus(StrEnum):
    PENDING = 'PENDING'
    SUCCEEDED = 'SUCCEEDED'
    FAILED = 'FAILED'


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
