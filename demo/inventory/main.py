import os
from typing import Annotated

import psycopg
from fastapi import FastAPI, Path
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from inventory.repository import InventoryRepository, PostgresInventoryRepository


class ItemResponse(BaseModel):
    sku: str
    name: str
    available: int


def create_app(repository: InventoryRepository | None = None) -> FastAPI:
    if repository is None:
        database_url = os.environ.get("INVENTORY_DATABASE_URL")
        if not database_url:
            raise ValueError("INVENTORY_DATABASE_URL is required")
        repository = PostgresInventoryRepository(database_url)

    app = FastAPI(title="Faultline Demo Inventory", version="0.1.0")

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

    return app
