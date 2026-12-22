# syntax=docker/dockerfile:1
FROM ghcr.io/dmno-dev/varlock:1.26.0 AS varlock

FROM python:3.15-alpine AS base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY --from=varlock /usr/local/bin/varlock /usr/local/bin/varlock
# hadolint ignore=DL3018
RUN apk add --no-cache ca-certificates libstdc++

FROM base AS production

COPY pyproject.toml uv.lock ./
COPY apps/api/pyproject.toml ./apps/api/pyproject.toml
COPY apps/worker/pyproject.toml ./apps/worker/pyproject.toml
COPY packages/core ./packages/core

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --package api --extra storage-azure

COPY .env.schema ./
COPY apps/api/.env.schema ./apps/api/.env.schema
COPY apps/api/src ./apps/api/src
COPY apps/api/alembic ./apps/api/alembic
COPY apps/api/alembic.ini ./apps/api/alembic.ini

RUN addgroup -g 1000 appuser && \
    adduser -D -u 1000 -G appuser -h /home/appuser -s /bin/sh appuser
USER 1000

WORKDIR /app/apps/api
EXPOSE 8000

ENTRYPOINT ["varlock", "run", "--inject", "vars", "--"]
CMD ["/app/.venv/bin/litestar", "--app", "src.main:app", "run", "--host", "0.0.0.0", "--port", "8000"]
