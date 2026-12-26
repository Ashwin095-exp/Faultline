import os
from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import FastAPI, Path
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from opentelemetry import trace

from common import AppError, ReservationInput, ReservationResult, configure_app
from inventory.repository import InventoryRepository, PostgresInventoryRepository
from inventory.reservations import ReservationRepository
from telemetry import Telemetry, configure_telemetry


class ItemResponse(BaseModel):
    sku: str
    name: str
    available: int


def create_app(
    repository: InventoryRepository | None = None,
    reservations: ReservationRepository | None = None,
    telemetry: Telemetry | None = None,
) -> FastAPI:
    if repository is None:
        database_url = os.environ.get("INVENTORY_DATABASE_URL")
        if not database_url:
            raise ValueError("INVENTORY_DATABASE_URL is required")
        repository = PostgresInventoryRepository(database_url)
    if reservations is None and isinstance(repository, PostgresInventoryRepository):
        reservations = ReservationRepository(repository.database_url)

    app = FastAPI(title="Faultline Demo Inventory", version="0.1.0")
    configure_app(app)

    @app.post("/api/v1/reservations", response_model=ReservationResult)
    def reserve(request: ReservationInput) -> ReservationResult:
        if reservations is None:
            raise AppError(503, "SERVICE_UNAVAILABLE", "Reservations are unavailable.")
        result = reservations.reserve(request)
        trace.get_current_span().set_attribute("faultline.reservation.state", result.state)
        return result

    @app.post("/api/v1/reservations/{order_id}/{action}", response_model=ReservationResult)
    def transition(order_id: UUID, action: str) -> ReservationResult:
        if reservations is None:
            raise AppError(503, "SERVICE_UNAVAILABLE", "Reservations are unavailable.")
        if action not in ("commit", "release"):
            raise AppError(404, "NOT_FOUND", "Unknown reservation action.")
        return reservations.transition(order_id, "committed" if action == "commit" else "released")

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        available = repository.ready()
        return JSONResponse(
            {"status": "ready" if available else "unavailable"},
            status_code=200 if available else 503,
        )

    @app.get("/api/v1/inventory/{sku}", response_model=ItemResponse)
    def get_item(sku: Annotated[str, Path(min_length=1, max_length=64)]) -> ItemResponse | JSONResponse:
        try:
            item = repository.find(sku)
        except psycopg.Error:
            return JSONResponse(
                {"error": {"code": "DATABASE_UNAVAILABLE", "message": "Inventory is unavailable."}},
                status_code=503,
            )
        if item is None:
            return JSONResponse(
                {"error": {"code": "ITEM_NOT_FOUND", "message": "Inventory item not found."}},
                status_code=404,
            )
        return ItemResponse(sku=item.sku, name=item.name, available=item.available)

    configure_telemetry(app, "inventory", telemetry=telemetry)
    return app
