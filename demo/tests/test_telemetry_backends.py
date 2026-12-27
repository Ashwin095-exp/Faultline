import json
import os
import time
from uuid import uuid4

import httpx
import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("TEST_TELEMETRY") != "1", reason="Requires the Compose telemetry stack",
)


def eventually(check, timeout=120):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            result = check()
            if result:
                return result
        except (httpx.HTTPError, ValueError, KeyError, IndexError) as exc:
            last = exc
        time.sleep(2)
    raise AssertionError(f"Telemetry did not arrive before timeout: {last}")


def find_services(value):
    names = set()
    if isinstance(value, dict):
        if value.get("key") == "service.name":
            names.add(value.get("value", {}).get("stringValue", ""))
        for child in value.values():
            names.update(find_services(child))
    elif isinstance(value, list):
        for child in value:
            names.update(find_services(child))
    return names


def test_real_telemetry_pipeline():
    trace_id = uuid4().hex
    gateway = os.environ["TEST_GATEWAY_URL"]
    with httpx.Client(timeout=10) as client:
        response = client.post(
            gateway + "/api/v1/orders",
            headers={"Idempotency-Key": "telemetry-" + uuid4().hex,
                     "traceparent": f"00-{trace_id}-{uuid4().hex[:16]}-01"},
            json={"lines": [{"sku": "DEMO-003", "quantity": 1}]},
        )
        assert response.status_code == 200, response.text
        assert response.json()["state"] == "completed"
        assert client.get(gateway + "/api/v1/orders/" + str(uuid4())).status_code == 404

        def tempo_trace():
            result = client.get(os.environ["TEST_TEMPO_URL"] + "/api/traces/" + trace_id,
                                headers={"Accept": "application/json"})
            result.raise_for_status()
            data = result.json()
            return data if {"gateway", "orders", "inventory", "payment"} <= find_services(data) else None

        trace = eventually(tempo_trace)
        assert "postgresql" in json.dumps(trace).lower()

        def prometheus_metrics():
            response = client.get(os.environ["TEST_PROMETHEUS_URL"] + "/api/v1/query",
                                  params={"query": 'faultline_http_server_requests_total{service_name="gateway"}'})
            response.raise_for_status()
            points = response.json()["data"]["result"]
            statuses = {p["metric"].get("http_response_status_code") for p in points
                        if float(p["value"][1]) > 0}
            return points if {"200", "404"} <= statuses else None

        eventually(prometheus_metrics)

        def latency():
            response = client.get(os.environ["TEST_PROMETHEUS_URL"] + "/api/v1/query",
                                  params={"query": 'faultline_http_server_duration_seconds_count{service_name="gateway"}'})
            response.raise_for_status()
            points = response.json()["data"]["result"]
            return points if any(float(p["value"][1]) > 0 for p in points) else None

        eventually(latency)

        def loki_logs():
            now = time.time_ns()
            response = client.get(os.environ["TEST_LOKI_URL"] + "/loki/api/v1/query_range", params={
                "query": '{service_name="gateway"} |= "' + trace_id + '"',
                "start": str(now - 300_000_000_000), "end": str(now), "limit": "20",
            }, headers={"X-Scope-OrgID": "faultline-demo"})
            response.raise_for_status()
            return response.json()["data"]["result"]

        streams = eventually(loki_logs)
        event = json.loads(streams[0]["values"][0][1])
        assert event["trace_id"] == trace_id
        assert len(event["span_id"]) == 16
        assert event["service_name"] == "gateway"
        assert event["environment"] == "local-demo"
        assert event["message"] == "HTTP request completed"
        assert event["http_status_code"] == 200
        assert event["duration_seconds"] > 0

        health = client.get(os.environ["TEST_GRAFANA_URL"] + "/api/health")
        health.raise_for_status()
        assert health.json()["database"] == "ok"
