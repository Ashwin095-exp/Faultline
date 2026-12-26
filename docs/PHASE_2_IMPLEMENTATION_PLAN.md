# Phase 2 — Telemetry implementation

## Scope and authorization

The owner explicitly accepted Phase 1 and authorized Phase 2 in the supplied continuation request. The demo remains the source of telemetry. No dependency graph, investigation engine, AI explanation, experiment controller or product frontend is included.

## Architecture

```text
Gateway -> Orders -> Inventory -> PostgreSQL
                  -> Payment   -> PostgreSQL
                  -> PostgreSQL
  |          |          |          |
  +----------+----------+----------+-- OTLP/gRPC -> Collector
                                                      |-> Tempo (traces)
                                                      |-> Loki (logs)
                                                      +-> Prometheus scrape endpoint
                                                            ^
                                                        Prometheus
Grafana -> Prometheus / Tempo / Loki
```

The Python SDK uses FastAPI, HTTPX and psycopg instrumentation. HTTP clients propagate W3C trace context. Service resources identify the service, version and environment. PostgreSQL spans cover instrumented driver operations. Request IDs remain a separate application correlation field.

The SDK exports in batches to the Collector. The Collector routes traces to Tempo and logs to Loki, and exposes metrics for Prometheus scraping. Grafana data sources are provisioned from `infra/telemetry/datasources.yaml`.

## Metrics

| Instrument | Meaning |
|---|---|
| `faultline.http.server.requests` | Completed requests by method, route template and status |
| `faultline.http.server.duration` | Request duration histogram in seconds |
| `faultline.http.server.active_requests` | Current in-flight requests by method |
| `faultline.orders.responses` | Order response count by state, including replays |

Prometheus converts names and attributes to its naming conventions. Use status codes for error rates and histogram buckets for latency. Health probes are excluded from application request metrics and logs. The SDK may also emit standard instrumentation metrics.

## Logs and correlation

Application request logs are JSON on stdout and in Loki. Fields include UTC timestamp, severity, service name, environment, message, operation, status and duration. Active spans add hexadecimal trace and span IDs. No request bodies are included in the application request log. Platform and process logs may use their own formats.

## Local operations

Set `FAULTLINE_DEMO_DB_PASSWORD` as for Phase 1, then run from the repository root.

```sh
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml up --build --wait
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml --profile test run --build --rm inventory-tests
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml down
```

The gateway is on port 8000, inventory on 8001, Grafana on 3000, Prometheus on 9090, Tempo on 3200 and Loki on 3100. Published ports bind to the local loopback address. The Collector is reached by the demo services inside Compose. Named volumes retain local backend data across restarts; down leaves volumes in place.

Telemetry retention is 24 hours. Container memory and CPU limits are set for the telemetry services. SDK queues and Collector export retries are bounded. Telemetry export is asynchronous and may drop data during extended outages. Application readiness depends on business dependencies, not telemetry availability.

## Testing

Run `python -m pytest -q` in `demo/` after `uv sync --locked` for non-Docker tests. The loopback integration test uses real HTTP and in-memory OpenTelemetry exporters. PostgreSQL and backend tests are skipped unless their environment is supplied by Compose.

The Compose test profile queries Tempo, Prometheus and Loki for actual emitted data. The Phase 2 workflow also runs the Phase 1 tests and repeats the suite after restarting telemetry components.

## Privacy and limitations

Application request logs contain selected operational fields. Independent security and privacy assessment remains outstanding. No experiment execution is enabled. The stack is intended for local demonstration. Telemetry storage is local and resource budgets have not been benchmarked on the owner's machine.

## Verification

The [Phase 2 CI run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51949222613) for `819bd134c029b6d4bddf73418f4c443bb2a4f13d` succeeded. The Compose stack started, all 15 tests passed twice, telemetry recovered after backend restarts, and a business request succeeded during Collector downtime. The [Phase 1 regression workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/51949222659) also passed.

Local execution returned 12 passed and 3 skipped. The skipped tests require PostgreSQL, the running gateway or the telemetry stack. CI ran them without skips. The test suite reports one Starlette test-client deprecation warning.

The loopback test verifies a single trace across all four services, correlated log IDs, request counts, latency observations and error status. The Compose test queries Tempo for the shared trace and PostgreSQL spans, Prometheus for request and duration data, and Loki for the matching JSON log. Grafana health was checked and data-source provisioning was configured. Queries through Grafana itself were not verified.

## Acceptance review

| Acceptance criterion | Status | Evidence |
|---|---|---|
| Distributed tracing | PASS | Loopback and Tempo trace queries |
| Cross-service context propagation | PASS | Four service names in one trace |
| Metrics collection | PASS | Request counts, duration and error status |
| Structured logging | PASS | JSON log records |
| Trace-log correlation | PASS | Matching trace and span identifiers |
| Prometheus integration | PASS | Live request and histogram queries |
| Tempo integration | PASS | Trace and PostgreSQL span data |
| Loki integration | PASS | Matching JSON log query |
| Grafana data sources | PARTIAL | Provisioning configured and Grafana health checked; datasource queries unverified |
| Security and redaction | NOT TESTED | Independent assessment required |
| Phase 1 regression tests | PASS | Phase 1 workflow and full Compose suite |
| CI verification | PASS | Successful startup, restart and Collector downtime checks |
| Documentation and GitHub sync | PASS | Plans and status updated with CI evidence |
| Documentation and GitHub sync | PASS | Plans and status updated with commit verification |

Eleven of thirteen criteria have full passing evidence, giving 85% by equal-weight criterion count. Owner acceptance remains pending.

## Operating limits

The SDK uses its default parent-based sampling policy. The local configuration uses bounded export queues and 24-hour backend retention. Resource limits are initial development settings and have not been measured on the owner's machine. Application readiness excludes optional telemetry backends.

The provisioned Grafana dashboard shows request rate, errors, latency, in-flight requests, Collector scrape health and scrape age. Scrape age measures the Prometheus sample timestamp. It does not establish that every service is emitting fresh data.

The Collector routes Loki data using the local `faultline-demo` tenant identifier. Telemetry may be dropped during prolonged outages. Independent security and privacy review, including exported attributes and redaction, remains outstanding.
