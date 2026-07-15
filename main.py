from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api import api
from src.broker import broker
from src.messaging import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    broker.include_router(router)
    await broker.start()
    yield
    await broker.stop()


app = FastAPI(lifespan=lifespan)
app.include_router(api)
