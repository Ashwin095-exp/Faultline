from fastapi.testclient import TestClient
import psycopg

from inventory.main import create_app
from inventory.repository import InventoryItem


class MemoryRepository:
    def __init__(self, available: bool = True) -> None:
        self.available = available

    def find(self, sku: str) -> InventoryItem | None:
        if sku == "DEMO-001":
            return InventoryItem(sku, "Notebook", 100)
        return None

    def ready(self) -> bool:
        return self.available


def test_inventory_lookup() -> None:
    with TestClient(create_app(MemoryRepository())) as client:
        response = client.get("/api/v1/inventory/DEMO-001")
        assert response.status_code == 200
        assert response.json() == {"sku": "DEMO-001", "name": "Notebook", "available": 100}
        missing = client.get("/api/v1/inventory/UNKNOWN")
        assert missing.status_code == 404
        assert missing.json()["error"]["code"] == "ITEM_NOT_FOUND"


def test_health_distinguishes_liveness_and_readiness() -> None:
    with TestClient(create_app(MemoryRepository(available=False))) as client:
        assert client.get("/health/live").status_code == 200
        assert client.get("/health/ready").status_code == 503


def test_sku_length_is_bounded() -> None:
    with TestClient(create_app(MemoryRepository())) as client:
        assert client.get("/api/v1/inventory/" + "A" * 65).status_code == 422


def test_database_failure_is_reported() -> None:
    class UnavailableRepository(MemoryRepository):
        def find(self, sku: str) -> InventoryItem | None:
            raise psycopg.OperationalError("database unavailable")

    with TestClient(create_app(UnavailableRepository())) as client:
        response = client.get("/api/v1/inventory/DEMO-001")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
