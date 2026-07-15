from pydantic import AmqpDsn, BaseModel, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class PostgresSettings(BaseModel):
    DB: str
    USER: str
    PASSWORD: str
    HOST: str
    PORT: str

    @property
    def dsn(self) -> PostgresDsn:
        return PostgresDsn(
            f'postgresql+asyncpg://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.DB}'
        )


class RabbitMQSettings(BaseSettings):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: str

    @property
    def dsn(self) -> AmqpDsn:
        return AmqpDsn(f'amqp://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/')


class Settings(BaseSettings):
    postgres: PostgresSettings
    rabbitmq: RabbitMQSettings

    model_config = SettingsConfigDict(
        env_nested_delimiter='_',
        env_nested_max_split=1,
        case_sensitive=False,
        extra='ignore',
        env_file='.env',
    )


settings = Settings()  # type: ignore
