FROM python:3.14.3-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

RUN apt-get update && apt-get install -y \
    gcc \
    && apt-get clean

RUN apt-get install -y postgresql-common && \
    /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y && \
    apt-get install -y postgresql-client-16

WORKDIR /app

COPY .python-version pyproject.toml uv.lock alembic.ini ./

RUN uv venv && uv sync --no-dev

COPY . .

RUN chmod +x ./entrypoint.sh

ENV PYTHONPATH=/app
