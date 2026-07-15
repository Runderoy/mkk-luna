from faststream import FastStream
from faststream.rabbit import RabbitBroker

from src.settings import settings

broker = RabbitBroker(str(settings.rabbitmq.dsn))

app = FastStream(broker)
