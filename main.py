from contextlib import asynccontextmanager

from fastapi import FastAPI
from faststream.rabbit import RabbitQueue

from src.api import api
from src.broker import broker
from src.messaging import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    broker.include_router(router)
    await broker.start()
    await broker.declare_queue(RabbitQueue('payments.dlq'))
    yield
    await broker.stop()


app = FastAPI(lifespan=lifespan)
app.include_router(api)
