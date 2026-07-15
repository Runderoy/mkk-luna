#!/bin/bash

until uv run alembic current; do
  sleep 2
done
uv run alembic upgrade head

uv run uvicorn main:app --host 0.0.0.0 --port 8000
