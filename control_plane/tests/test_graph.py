import asyncio
import base64
from datetime import datetime, timezone
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from faultline.graph import build_graph, identifier, upstream_impact
from faultline.main import create_app
from faultline.tempo import TempoTraceSource, TelemetryUnavailable

TRACE = "1" * 32
ROOT = "1" * 16
CHILD = "2" * 16
NEXT = "3" * 16
START = 1_750_000_000_000_000_000


def batch(service, spans):
    return {"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": service}}]},
            "scopeSpans": [{"spans": spans}]}


def span(sid, parent=None, kind=2, name="POST /orders", start=START):
    result = {"traceId": TRACE, "spanId": sid, "kind": kind, "name": name,
              "startTimeUnixNano": str(start)}
    if parent:
        result["parentSpanId"] = parent
    return result


def trace():
    return {"batches": [batch("gateway", [span(ROOT, kind=3)]),
                        batch("orders", [span(CHILD, ROOT), span(NEXT, ROOT, start=START + 1000)])]}


def test_extracts_direct_evidence_and_is_deterministic():
    result = build_graph([(TRACE, trace())])
    assert result.state == "observed"
    assert [n.id for n in result.nodes] == ["gateway", "orders"]
    edge, = result.edges
    assert (edge.source, edge.target, edge.observation_count) == ("gateway", "orders", 2)
    assert edge.trace_ids == [TRACE]
    assert edge.operations == ["POST /orders"]
    assert edge.first_observed == datetime.fromtimestamp(1_750_000_000, timezone.utc)
    assert edge.last_observed > edge.first_observed
    assert result == build_graph([(TRACE, trace())])


def test_duplicate_traces_and_spans_do_not_double_count():
    payload = trace()
    payload["batches"][1]["scopeSpans"][0]["spans"].append(span(CHILD, ROOT))
    edge, = build_graph([(TRACE, payload), (TRACE, payload)]).edges
    assert edge.observation_count == 2


def test_missing_parent_and_malformed_spans_are_partial():
    payload = {"batches": [batch("orders", [span(CHILD, ROOT), {"spanId": "bad"}, None]), None]}
    result = build_graph([(TRACE, payload)])
    assert result.state == "partial"
    assert not result.edges
    assert any("missing parents" in warning for warning in result.warnings)


@pytest.mark.parametrize("payload", [None, [], {}, {"batches": "bad"}, {"batches": [None]}])
def test_malformed_trace_is_not_evidence(payload):
    result = build_graph([(TRACE, payload)])
    assert result.state == "partial"
    assert not result.edges


def test_conflicting_ids_are_omitted_and_out_of_window_edges_excluded():
    payload = trace()
    payload["batches"][1]["scopeSpans"][0]["spans"].append(span(CHILD, ROOT, name="different"))
    result = build_graph([(TRACE, payload)], end_ns=START)
    assert result.state == "partial"
    assert not result.edges


def test_identifier_accepts_otlp_base64():
    encoded = base64.b64encode(bytes.fromhex(ROOT)).decode()
    assert identifier(encoded, 8) == ROOT
    assert identifier("0000000000000000", 8) is None


def test_impact_handles_cycles_and_unknown_services():
    payload = trace()
    payload["batches"][0]["scopeSpans"][0]["spans"].append(span("4" * 16, CHILD))
    graph = build_graph([(TRACE, payload)])
    assert upstream_impact(graph, "gateway").upstream_services == ["orders"]
    assert upstream_impact(graph, "orders").upstream_services == ["gateway"]
    assert upstream_impact(graph, "unknown") is None


def test_api_returns_graph_and_validates_parameters():
    class Source:
        async def graph(self, window_minutes, limit):
            assert (window_minutes, limit) == (15, 10)
            return build_graph([(TRACE, trace())])

    with TestClient(create_app(Source())) as client:
        response = client.get("/api/v1/service-graph", params={"window_minutes": 15, "limit": 10})
        assert response.status_code == 200
        assert response.json()["edges"][0]["trace_ids"] == [TRACE]
        assert response.json()["nodes"][0]["position"] == {"x": 0, "y": 0}
        assert client.get("/api/v1/service-graph", params={"limit": 101}).status_code == 422
        assert client.get("/api/v1/service-graph", params={"window_minutes": 0}).status_code == 422


def test_api_surfaces_unavailable_telemetry():
    class Source:
        async def graph(self, window_minutes, limit):
            raise TelemetryUnavailable

    with TestClient(create_app(Source())) as client:
        response = client.get("/api/v1/service-graph")
        assert response.status_code == 503
        assert response.json()["detail"] == "Tempo telemetry is unavailable"


def test_tempo_search_and_trace_fetch(monkeypatch):
    original = httpx.AsyncClient

    def respond(request):
        if request.url.path == "/api/search":
            assert request.url.params["limit"] == "10"
            return httpx.Response(200, json={"traces": [{"traceID": TRACE}]})
        assert request.url.path == "/api/traces/" + TRACE
        return httpx.Response(200, json=trace())

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original(
        transport=httpx.MockTransport(respond), **kwargs))
    monkeypatch.setattr("faultline.tempo.time", SimpleNamespace(time=lambda: START / 1e9 + 10))
    result = asyncio.run(TempoTraceSource("http://tempo").graph(60, 10))
    assert result.window_start < result.window_end
    assert result.edges[0].observation_count == 2


def test_tempo_search_failure_is_unavailable(monkeypatch):
    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original(
        transport=httpx.MockTransport(lambda request: httpx.Response(503)), **kwargs))
    with pytest.raises(TelemetryUnavailable):
        asyncio.run(TempoTraceSource("http://tempo").graph(60, 10))
