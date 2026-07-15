import asyncio
import random
from typing import Protocol

from src.schemas import PaymentDTO


class PaymentGateway(Protocol):
    async def process(self, payment: PaymentDTO) -> bool: ...


class DummyPaymentGateway:
    SUCCESS_CHANCE = 0.9
    PROCESSING_TIME_SPREAD = (2, 5)

    async def process(self, payment: PaymentDTO) -> bool:
        await asyncio.sleep(random.uniform(*self.PROCESSING_TIME_SPREAD))
        if random.random() > self.SUCCESS_CHANCE:
            return False
        return True
