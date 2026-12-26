"""Exercise provisioned data sources through Grafana's query API."""
import json
import os
import time
from uuid import uuid4

import httpx
import pytest

from test_telemetry_backends import eventually


@pytest.mark.skipif(
    os.getenv("TEST_TELEMETRY") != "1" or not os.getenv("TEST_GRAFANA_QUERY_TOKEN"),
    reason="Requires the telemetry stack and an authorized Grafana query token",
)
def test_grafana_queries_provisioned_sources():
    trace_id = uuid4().hex
    grafana = os.environ["TEST_GRAFANA_URL"]
    with httpx.Client(
        timeout=15, headers={"Authorization": "Bearer " + os.environ["TEST_GRAFANA_QUERY_TOKEN"]},
    ) as client:
        # Keep the Grafana client separate from the application request.
        response = httpx.post(
            os.environ["TEST_GATEWAY_URL"] + "/api/v1/orders",
            headers={"Idempotency-Key": "grafana-" + uuid4().hex,
                     "traceparent": f"00-{trace_id}-{uuid4().hex[:16]}-01"},
            json={"lines": [{"sku": "DEMO-003", "quantity": 1}]}, timeout=15,
        )
        response.raise_for_status()
        assert response.json()["state"] == "completed"

        sources = {
            "prometheus": ("prometheus", "http://prometheus:9090"),
            "tempo": ("tempo", "http://tempo:3200"),
            "loki": ("loki", "http://loki:3100"),
        }
        for name, (kind, url) in sources.items():
            uid = "faultline-" + name
            result = client.get(grafana + "/api/datasources/uid/" + uid)
            result.raise_for_status()
            source = result.json()
            assert (source["uid"], source["type"], source["url"], source["access"]) == (
                uid, kind, url, "proxy",
            )

        queries = [
            {"refId": "P", "datasource": {"type": "prometheus", "uid": "faultline-prometheus"},
             "expr": 'faultline_http_server_requests_total{service_name="gateway"}',
             "instant": True, "range": False},
            {"refId": "T", "datasource": {"type": "tempo", "uid": "faultline-tempo"},
             "queryType": "traceId", "query": trace_id},
            {"refId": "L", "datasource": {"type": "loki", "uid": "faultline-loki"},
             "queryType": "range", "expr": '{service_name="gateway"} |= "' + trace_id + '"',
             "maxLines": 100},
        ]

        def query_frames(query):
            now = int(time.time() * 1000)
            response = client.post(grafana + "/api/ds/query", json={
                "from": str(now - 300_000), "to": str(now),
                "queries": [{**query, "intervalMs": 1000, "maxDataPoints": 1000}],
            })
            response.raise_for_status()
            result = response.json()["results"][query["refId"]]
            if result.get("error"):
                raise ValueError("Grafana query returned an error")
            frames = result.get("frames", [])
            if not any(any(values for values in frame.get("data", {}).get("values", []))
                       for frame in frames):
                return None
            if query["refId"] in ("T", "L") and trace_id not in json.dumps(frames):
                return None
            return frames

        for query in queries:
            eventually(lambda: query_frames(query))
