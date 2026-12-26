import os
from typing import Annotated
from uuid import UUID

import httpx
from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

from common import OrderInput, OrderResult, call_service, configure_app, service_ready, validate_response
from telemetry import Telemetry, configure_telemetry


def create_app(orders: httpx.Client | None = None, telemetry: Telemetry | None = None) -> FastAPI:
    if orders is None:
        orders = httpx.Client(base_url=os.environ["ORDER_URL"], timeout=20)
    app = FastAPI(title="Faultline Demo Gateway", version="0.1.0")
    configure_app(app)

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        available = service_ready(orders)
        return JSONResponse({"status": "ready" if available else "unavailable"},
                            status_code=200 if available else 503)

    @app.post("/api/v1/orders", response_model=OrderResult)
    def create_order(
        body: OrderInput, request: Request,
        key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128)],
    ) -> OrderResult:
        result = call_service(orders, "POST", "/api/v1/orders", request.state.request_id,
                              body.model_dump(mode="json"), {"Idempotency-Key": key})
        return validate_response(OrderResult, result)

    @app.get("/api/v1/orders/{order_id}", response_model=OrderResult)
    def get_order(order_id: UUID, request: Request) -> OrderResult:
        result = call_service(orders, "GET", f"/api/v1/orders/{order_id}", request.state.request_id)
        return validate_response(OrderResult, result)

    configure_telemetry(app, "gateway", [orders], telemetry)
    return app
