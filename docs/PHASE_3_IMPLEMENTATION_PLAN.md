# Phase 3 — Service dependency graph

## Scope

The owner authorized an evidence-derived backend graph. This slice queries Tempo, extracts direct cross-service parent/child relationships ending at server spans, and returns a directed NetworkX graph as versioned JSON. No frontend, AI or experiment execution is included.

## Implementation plan

1. Query Tempo search for a bounded time window and fetch the returned traces.
2. Normalize resource service names, span IDs, parents, kinds and timestamps. Ignore malformed spans and avoid bridging missing parents.
3. Aggregate unique destination spans into directed edges with operation names, trace references, counts and observation times.
4. Expose the graph through `/api/v1/service-graph`, including partial-data and unavailable states.
5. Test extraction, duplicates, malformed input, API behavior and backend failures with deterministic fixtures. Run existing regressions and record live verification separately.

## Evidence limits

Tempo search is bounded by the requested trace limit. Sampling, retention, incomplete traces and search limits can hide dependencies. An absent edge is not proof of absence. Only direct cross-service parent/child evidence is reported as observed. No inferred edges are synthesized. PostgreSQL spans in the demo generally belong to the calling service, so they do not establish a separate database service node.

## API

`GET /api/v1/service-graph?window_minutes=60&limit=50` returns React Flow compatible nodes and directed edges. The window is bounded to 1–1440 minutes and the trace limit to 1–100. Edges include the number of unique destination spans, operation names, trace IDs, and first and last observation times. Node positions are deterministic initial layout coordinates. The response includes the observation window, warnings and a state of `observed`, `partial` or `empty`. A Tempo failure returns HTTP 503.

For illustration, an edge has the following shape. Values in this example are illustrative.

```json
{
  "id": "7:gatewayorders",
  "source": "gateway",
  "target": "orders",
  "observation_count": 1,
  "operations": ["POST /api/v1/orders"],
  "trace_ids": ["11111111111111111111111111111111"],
  "first_observed": "2025-06-15T15:06:40Z",
  "last_observed": "2025-06-15T15:06:40Z",
  "evidence": "observed"
}
```

`GET /api/v1/service-graph/impact?service=inventory` lists upstream services reachable through observed edges. A service absent from the window returns HTTP 404. This traversal shows possible upstream exposure, not a claim that a failure occurred.

## Local development

From `control_plane/`, run `uv sync --locked` and `uv run --locked pytest -q -rs`. The live test requires `TEST_CONTROL_PLANE_URL` and `TEST_GATEWAY_URL`; the Compose graph-test profile supplies them. Set `FAULTLINE_TEMPO_URL` to the Tempo base URL when running the API outside Compose. The default is `http://127.0.0.1:3200`.

## Verification

Local graph tests passed with 15 passed and 1 live test skipped because the Compose endpoints were unavailable to that test run. Local Phase 1 and Phase 2 regression tests returned 12 passed and 3 skipped because the database and Compose test environment were not supplied. The CI workflow also runs the live graph test against the Compose stack. Phase 3 acceptance remains pending owner review.

The [Compose telemetry and graph workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/53176751814) succeeded for `9537365a9cc33bcb086c5836a1ed6c52da1e2405`. The graph suite reported 16 passed, including the live Gateway-to-Tempo test. The Phase 2 runs each reported 15 passed and 1 skipped for the deferred Grafana query check. The [Phase 1 workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/53176751769) succeeded with 14 passed and 2 skipped.

## Acceptance review follow-up

Node inclusion now follows the observation window. An out-of-window parent remains included when it supports an in-window observed edge. Unbounded graph construction retains all observed services. Empty search results accept an omitted `traces` field when a valid metrics object is present. Malformed responses remain unavailable. This follows the pinned Tempo 2.8.2 [response definition](https://github.com/grafana/tempo/blob/v2.8.2/pkg/tempopb/tempo.pb.go) and [HTTP tests](https://github.com/grafana/tempo/blob/v2.8.2/modules/frontend/search_handlers_test.go).

Tests cover partial trace retrieval, multiple upstream services, cycles, disconnected nodes and impact API responses and validation. Local graph tests reported 39 passed and 1 live test skipped because the Compose endpoints were unavailable. Local application and telemetry regressions reported 12 passed and 3 skipped for missing gateway, database or Compose test configuration. The live test is also configured in CI. Phase 3 owner acceptance remains pending. Phase 2 Grafana and privacy/redaction verification remain deferred.
