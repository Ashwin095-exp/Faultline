import os
from typing import Annotated
from uuid import UUID

import httpx
from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from opentelemetry import trace

from common import (
    AppError, OrderInput, OrderResult, PaymentResult, ReservationResult,
    call_service, configure_app, service_ready, validate_response,
)
from orders.repository import OrderRepository
from telemetry import Telemetry, configure_telemetry


def create_app(
    repository: OrderRepository | None = None,
    inventory: httpx.Client | None = None,
    payment: httpx.Client | None = None,
    telemetry: Telemetry | None = None,
) -> FastAPI:
    if repository is None:
        repository = OrderRepository(os.environ["ORDER_DATABASE_URL"])
    if inventory is None:
        inventory = httpx.Client(base_url=os.environ["INVENTORY_URL"], timeout=5)
    if payment is None:
        payment = httpx.Client(base_url=os.environ["PAYMENT_URL"], timeout=5)
    app = FastAPI(title="Faultline Demo Orders", version="0.1.0")
    configure_app(app)

    def coordinate(order_id: UUID, order: OrderInput, request_id: str) -> OrderResult:
        try:
            reservation = validate_response(ReservationResult, call_service(
                inventory, "POST", "/api/v1/reservations", request_id,
                {"order_id": str(order_id), "lines": [line.model_dump() for line in order.lines]},
            ))
        except AppError as exc:
            if exc.code == "INSUFFICIENT_INVENTORY":
                return OrderResult(order_id=order_id, state="insufficient_inventory")
            raise
        payment_result = validate_response(PaymentResult, call_service(
            payment, "POST", "/api/v1/payments", request_id,
            {"order_id": str(order_id), "amount_cents": reservation.total_cents,
             "currency": "USD", "method": order.payment_method},
        ))
        action = "commit" if payment_result.state == "approved" else "release"
        await_result = call_service(
            inventory, "POST", f"/api/v1/reservations/{order_id}/{action}", request_id,
        )
        validate_response(ReservationResult, await_result)
        return OrderResult(
            order_id=order_id,
            state="completed" if action == "commit" else "payment_declined",
            total_cents=reservation.total_cents,
        )

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        available = repository.ready() and service_ready(inventory) and service_ready(payment)
        return JSONResponse({"status": "ready" if available else "unavailable"},
                            status_code=200 if available else 503)

    @app.post("/api/v1/orders", response_model=OrderResult)
    def create_order(
        body: OrderInput, request: Request,
        key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128)],
    ) -> OrderResult:
        order_id = repository.create(key, body)
        result = repository.process(
            order_id, lambda identifier, order: coordinate(identifier, order, request.state.request_id),
        )
        trace.get_current_span().set_attribute("faultline.order.state", result.state)
        app.state.telemetry.outcomes.add(1, {"order.state": result.state})
        return result

    @app.get("/api/v1/orders/{order_id}", response_model=OrderResult)
    def get_order(order_id: UUID) -> OrderResult:
        return repository.find(order_id)

    configure_telemetry(app, "orders", [inventory, payment], telemetry)
    return app
