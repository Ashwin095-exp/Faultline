import os

import psycopg
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from opentelemetry import trace

from common import AppError, PaymentInput, PaymentResult, configure_app
from telemetry import Telemetry, configure_telemetry


class PaymentRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def ready(self) -> bool:
        try:
            with psycopg.connect(self.database_url, connect_timeout=3) as connection:
                connection.execute("SELECT order_id FROM payment.results LIMIT 1")
            return True
        except psycopg.Error:
            return False

    def pay(self, request: PaymentInput) -> PaymentResult:
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            connection.execute(
                "INSERT INTO payment.results (order_id, amount_cents, currency, method, state) "
                "VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (request.order_id, request.amount_cents, request.currency, request.method, request.method),
            )
            row = connection.execute(
                "SELECT amount_cents, currency, method, state FROM payment.results WHERE order_id = %s",
                (request.order_id,),
            ).fetchone()
            if row[:3] != (request.amount_cents, request.currency, request.method):
                raise AppError(409, "IDEMPOTENCY_CONFLICT", "Payment payload differs.")
            return PaymentResult(order_id=request.order_id, state=row[3])


def create_app(repository: PaymentRepository | None = None, telemetry: Telemetry | None = None) -> FastAPI:
    if repository is None:
        repository = PaymentRepository(os.environ["PAYMENT_DATABASE_URL"])
    app = FastAPI(title="Faultline Demo Payment", version="0.1.0")
    configure_app(app)

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        available = repository.ready()
        return JSONResponse({"status": "ready" if available else "unavailable"},
                            status_code=200 if available else 503)

    @app.post("/api/v1/payments", response_model=PaymentResult)
    def pay(request: PaymentInput) -> PaymentResult:
        result = repository.pay(request)
        trace.get_current_span().set_attribute("faultline.payment.state", result.state)
        return result

    configure_telemetry(app, "payment", telemetry=telemetry)
    return app
