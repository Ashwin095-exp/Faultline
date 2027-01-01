import os
import time
from uuid import uuid4

import httpx
import pytest


@pytest.mark.skipif(not os.getenv("TEST_CONTROL_PLANE_URL") or not os.getenv("TEST_GATEWAY_URL"),
                    reason="Requires the Compose control plane and gateway")
def test_live_gateway_trace_produces_dependencies():
    trace_id = uuid4().hex
    with httpx.Client(timeout=10) as client:
        response = client.post(
            os.environ["TEST_GATEWAY_URL"] + "/api/v1/orders",
            headers={"Idempotency-Key": "graph-" + uuid4().hex,
                     "traceparent": f"00-{trace_id}-{uuid4().hex[:16]}-01"},
            json={"lines": [{"sku": "DEMO-003", "quantity": 1}]},
        )
        response.raise_for_status()
        assert response.json()["state"] == "completed"
        deadline = time.monotonic() + 120
        expected = {("gateway", "orders"), ("orders", "inventory"), ("orders", "payment")}
        while time.monotonic() < deadline:
            response = client.get(os.environ["TEST_CONTROL_PLANE_URL"] + "/api/v1/service-graph",
                                  params={"window_minutes": 5, "limit": 100})
            response.raise_for_status()
            edges = {(edge["source"], edge["target"]) for edge in response.json()["edges"]
                     if trace_id in edge["trace_ids"]}
            if expected <= edges:
                return
            time.sleep(2)
    pytest.fail(f"Trace {trace_id} did not produce all expected observed edges before timeout")
