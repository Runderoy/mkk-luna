import asyncio
from datetime import UTC, datetime

from sqlalchemy import select

from src.broker import broker
from src.db import session_factory
from src.models import OutboxModel, OutboxStatus


class OutboxRelay:
    BATCH_SIZE = 100
    PUBLISH_DELAY = 1

    def __init__(self):
        self.broker = broker
        self.session_factory = session_factory

    async def run(self) -> None:
        while True:
            await asyncio.shield(self._publish())
            await asyncio.sleep(self.PUBLISH_DELAY)

    async def _publish(self) -> None:
        async with self.session_factory() as session:
            messages = (
                (
                    await session.execute(
                        select(OutboxModel)
                        .where(OutboxModel.status == OutboxStatus.PENDING)
                        .order_by(OutboxModel.created_at)
                        .limit(self.BATCH_SIZE)
                        .with_for_update(skip_locked=True)
                    )
                )
                .scalars()
                .all()
            )
            try:
                for message in messages:
                    await self.broker.publish(
                        message=message.body,
                        queue=message.queue,
                        headers=message.headers,
                        message_id=str(message.message_id),
                    )
                    message.status = OutboxStatus.SENT
                    message.published_at = datetime.now(UTC)
                await session.commit()
            except Exception:
                await session.rollback()


relay = OutboxRelay()
