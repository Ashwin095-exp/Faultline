FROM python:3.14.0-slim AS base
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.12.17 /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY faultline ./faultline
ENV PATH="/app/.venv/bin:$PATH"

FROM base AS test
RUN uv sync --locked
COPY tests ./tests
CMD ["python", "-m", "pytest", "-q", "-rs"]

FROM base AS runtime
CMD ["uvicorn", "faultline.main:app", "--host", "0.0.0.0", "--port", "8080"]
