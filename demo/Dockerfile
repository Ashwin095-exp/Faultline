FROM python:3.14.0-slim AS base
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.12.17 /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY inventory ./inventory
COPY common.py ./
COPY telemetry.py ./
COPY payment ./payment
COPY orders ./orders
COPY gateway ./gateway
ENV PATH="/app/.venv/bin:$PATH"

FROM base AS test
RUN uv sync --locked
COPY tests ./tests
CMD ["python", "-m", "pytest", "-q"]

FROM base AS runtime
CMD ["uvicorn", "inventory.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
