import os

import pytest
from fastapi.testclient import TestClient

from inventory.main import create_app
from inventory.repository import PostgresInventoryRepository


@pytest.mark.skipif(
    not os.environ.get("TEST_INVENTORY_DATABASE_URL"),
    reason="Set TEST_INVENTORY_DATABASE_URL to a seeded demo database",
)
def test_seeded_postgres_inventory() -> None:
    repository = PostgresInventoryRepository(os.environ["TEST_INVENTORY_DATABASE_URL"])
    with TestClient(create_app(repository)) as client:
        assert client.get("/health/ready").status_code == 200
        response = client.get("/api/v1/inventory/DEMO-001")
        assert response.status_code == 200
        assert response.json() == {"sku": "DEMO-001", "name": "Notebook", "available": 100}
