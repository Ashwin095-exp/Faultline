import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import httpx
import psycopg
import pytest


@pytest.mark.skipif(
    not os.environ.get("TEST_GATEWAY_URL") or not os.environ.get("TEST_INVENTORY_DATABASE_URL"),
    reason="Set gateway and database URLs for the network journey",
)
def test_network_order_journey():
    database_url = os.environ["TEST_INVENTORY_DATABASE_URL"]
    sku = "TEST-" + uuid4().hex
    prefix = "test-" + uuid4().hex
    with psycopg.connect(database_url) as connection:
        connection.execute(
            "INSERT INTO inventory.items (sku, name, available, unit_price_cents) VALUES (%s, %s, %s, %s)",
            (sku, "Journey test item", 3, 1200),
        )
    try:
        with httpx.Client(base_url=os.environ["TEST_GATEWAY_URL"], timeout=25) as client:
            def submit(suffix, quantity, method="approved"):
                return client.post(
                    "/api/v1/orders", headers={"Idempotency-Key": prefix + suffix},
                    json={"lines": [{"sku": sku, "quantity": quantity}], "payment_method": method},
                )

            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(lambda _: submit("-ok", 2), range(4)))
            first = results[0]
            assert first.status_code == 200, first.text
            assert first.json()["state"] == "completed"
            assert all(result.status_code == 200 and result.json() == first.json() for result in results)
            assert submit("-ok", 2).json() == first.json()
            assert submit("-ok", 1).status_code == 409
            assert submit("-stock", 2).json()["state"] == "insufficient_inventory"
            assert submit("-decline", 1, "declined").json()["state"] == "payment_declined"
            assert client.get("/api/v1/orders/" + first.json()["order_id"]).json() == first.json()
        with psycopg.connect(database_url) as connection:
            assert connection.execute(
                "SELECT available FROM inventory.items WHERE sku = %s", (sku,),
            ).fetchone()[0] == 1
            ids = connection.execute(
                "SELECT order_id FROM orders.records WHERE idempotency_key IN (%s, %s, %s)",
                (prefix + "-ok", prefix + "-stock", prefix + "-decline"),
            ).fetchall()
            assert len(ids) == 3
            assert connection.execute(
                "SELECT count(*) FROM payment.results WHERE order_id = ANY(%s)",
                ([row[0] for row in ids],),
            ).fetchone()[0] == 2
    finally:
        # Remove only records created by this test.
        with psycopg.connect(database_url) as connection:
            ids = connection.execute(
                "SELECT order_id FROM orders.records WHERE idempotency_key IN (%s, %s, %s)",
                (prefix + "-ok", prefix + "-stock", prefix + "-decline"),
            ).fetchall()
            for (order_id,) in ids:
                connection.execute("DELETE FROM payment.results WHERE order_id = %s", (order_id,))
                connection.execute("DELETE FROM inventory.reservations WHERE order_id = %s", (order_id,))
                connection.execute("DELETE FROM orders.records WHERE order_id = %s", (order_id,))
            connection.execute("DELETE FROM inventory.items WHERE sku = %s", (sku,))
