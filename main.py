import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from faststream.rabbit import RabbitQueue

from src.api import api
from src.broker import broker
from src.messaging import router
from src.relay import relay


@asynccontextmanager
async def lifespan(app: FastAPI):
    broker.include_router(router)
    await broker.start()
    await broker.declare_queue(RabbitQueue('payments.dlq'))
    task = asyncio.create_task(relay.run())

    yield

    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    await broker.stop()


app = FastAPI(lifespan=lifespan)
app.include_router(api)
