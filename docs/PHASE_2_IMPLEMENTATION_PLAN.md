# Phase 2 — Telemetry implementation

## Owner closure decision

The owner accepted Phase 2 with documented limitations and authorized Phase 3. Grafana data-source query verification is DEFERRED. Privacy/redaction verification is NOT TESTED and DEFERRED. Both remain in the future verification backlog. Historical passing local and CI results below retain their original scope. Independent assessment remains outstanding.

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

The [Phase 2 CI run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51949736764) for `8c2d39ff4c77ce5ecdda3569f32cad574efbb414` succeeded. The Compose stack started, all 15 tests passed twice, telemetry recovered after backend restarts, and a business request succeeded during Collector downtime. The [Phase 1 regression workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/51949736751) also passed.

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
| Grafana data sources | PARTIAL | Provisioning configured and Grafana health checked; query test skipped |
| Security and redaction | NOT TESTED | Automated verification not performed; independent assessment outstanding |
| Phase 1 regression tests | PASS | Phase 1 workflow and full Compose suite |
| CI verification | PASS | Successful startup, restart and Collector downtime checks |
| Documentation and GitHub sync | PASS | Plans and status updated with CI evidence |

Eleven of thirteen criteria have full passing evidence, giving 85% by equal-weight criterion count. Owner acceptance remains pending.

## Verification closure

The Grafana query integration test is designed to check provisioned identifiers, types, URLs and proxy configuration. It queries Prometheus, Tempo and Loki through `/api/ds/query` and requires populated results for a newly emitted trace and log. It requires an existing Grafana query token valid for the running instance. Without one, the test is skipped and Grafana query verification remains PARTIAL. The CI workflow can receive a token through its `FAULTLINE_GRAFANA_QUERY_TOKEN` secret. A token for a different Grafana instance will not verify this stack.

The [verification CI run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51950661366) completed successfully for `874f99b2069217c05dc1fca3d60af62410f19a71`. Both full-stack runs reported 15 passed and 1 skipped. The Grafana query test was the skipped test because no token was available for that instance. The [Phase 1 regression run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51950661360) passed. Local tests reported 12 passed and 4 skipped.

The query payload follows the [Grafana data-source API](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/api-legacy/data_source/) and the Grafana 12.1.1 Tempo and Loki query models. Live query results remain unverified.

Automated security and redaction testing was not performed. Independent security and privacy assessment is also outstanding and remains a separate activity. Neither provisioning nor direct backend queries establish those results.

### Final closure review

The [Phase 2 workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/51951098311) and [Phase 1 regression workflow](https://github.com/Ashwin095-exp/Faultline/actions/runs/51951098487) succeeded for `77d81ec4ca46761bcb9a70877de7ec75cfd00553`. The local suite again returned 12 passed and 4 skipped. The previously recorded Grafana test remains unverified without an instance-valid token. No automated privacy tests were executed in this review. The acceptance table remains at 11 of 13 fully verified criteria.

## Operating limits

The SDK uses its default parent-based sampling policy. The local configuration uses bounded export queues and 24-hour backend retention. Resource limits are initial development settings and have not been measured on the owner's machine. Application readiness excludes optional telemetry backends.

The provisioned Grafana dashboard shows request rate, errors, latency, in-flight requests, Collector scrape health and scrape age. Scrape age measures the Prometheus sample timestamp. It does not establish that every service is emitting fresh data.

The Collector routes Loki data using the local `faultline-demo` tenant identifier. Telemetry may be dropped during prolonged outages. Independent security and privacy review, including exported attributes and redaction, remains outstanding.

## Closure review evidence

The [Phase 2 run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51951614563) for `6802d1516a888e729584a50a3458fd11977f97f4` succeeded. Its two Compose test runs each reported 15 passed and 1 skipped. The Grafana query test was skipped, so Prometheus, Tempo and Loki queries through Grafana remain unverified. The workflow's Collector downtime check succeeded. The [Phase 1 run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51951614386) succeeded with 14 passed and 2 skipped.

The local application and telemetry regression run returned 12 passed and 3 skipped. The skips require a running gateway, PostgreSQL and the Compose telemetry stack respectively. Automated privacy tests were not executed in this review. Independent assessment remains outstanding. The acceptance count remains 11 of 13 fully verified criteria (85%). Owner acceptance is pending.

### Grafana follow-up

The [Phase 2 CI run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51952476721) for `71920f4c230c799b6e3b256c17e080047c0807e2` reported 15 passed and 1 skipped in each Compose run. The Grafana query test was skipped. No new live Grafana query evidence is available, so its status remains PARTIAL. The [Phase 1 CI run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51952476709) succeeded with 14 passed and 2 skipped. A subsequent local Phase 1 run reported 11 passed and 2 skipped because the gateway and PostgreSQL test environments were unavailable.

The latest local application and telemetry regression run returned 12 passed and 3 skipped. The gateway, PostgreSQL and Compose telemetry tests require running services. No new Grafana query verification was executed in this follow-up. Prometheus, Tempo and Loki results through Grafana remain unverified.

### Local live telemetry verification

The local live backend test passed against the running Compose stack. A second run with the in-memory telemetry test reported 2 passed. The live test generated a Gateway order and checked the shared trace across four services, PostgreSQL spans, positive Prometheus request and duration counts, and a Loki JSON log correlated by trace ID. It also checked Grafana health. These are direct backend queries and a health check, so Grafana data-source queries remain PARTIAL. The Prometheus counters are aggregate values and do not uniquely identify the test request. The independent assessment remains outstanding.

The latest local application and live telemetry regression run reported 13 passed and 2 skipped. The network journey and PostgreSQL tests lacked their required database test configuration. This run did not verify privacy or Grafana query criteria.
