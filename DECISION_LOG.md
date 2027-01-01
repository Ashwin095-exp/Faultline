# Decision log

The project owner approved the architecture direction and authorized Phase 1 in the architecture sign-off. The individual records below capture that approval. Detailed implementation proposals remain subject to review.

## Approved architecture

| ADR | Decision |
|---|---|
| [001](docs/adr/001-modular-fastapi-control-plane.md) | Modular FastAPI control plane |
| [002](docs/adr/002-separate-distributed-demo.md) | Separate distributed demo |
| [003](docs/adr/003-opentelemetry-standard.md) | OpenTelemetry, Prometheus, Tempo and Loki |
| [004](docs/adr/004-deterministic-investigation.md) | Deterministic investigation |
| [005](docs/adr/005-optional-ai-explanation.md) | Optional AI explanation |
| [006](docs/adr/006-local-compose-infrastructure.md) | Local Compose infrastructure |
| [007](docs/adr/007-postgresql-persistence.md) | PostgreSQL persistence |
| [008](docs/adr/008-real-data-in-product-views.md) | Real data or labelled fixtures |
| [009](docs/adr/009-frontend-direction.md) | Frontend direction |
| [010](docs/adr/010-initial-identity-and-processing.md) | Single workspace and synchronous processing |
| [011](docs/adr/011-api-and-evidence-conventions.md) | API and evidence conventions |
| [012](docs/adr/012-experiment-scope.md) | Experiment scope and required independent review |

## Pending details

Exact runtime and dependency versions, resource budgets, retention values, detailed write contracts, charting library and hosting provider remain open. No hosting commitment or experiment execution approval is recorded.

See the [Phase 1 implementation plan](docs/PHASE_1_IMPLEMENTATION_PLAN.md) for proposed contracts and slice scope.

## Phase gates

- The owner explicitly accepted Phase 1 and authorized Phase 2 in the Phase 2 continuation request.
- The telemetry implementation follows ADR-003. Its local configuration and verification are recorded in the [Phase 2 plan](docs/PHASE_2_IMPLEMENTATION_PLAN.md).

## Phase 2 implementation choices

- OTLP/gRPC feeds the Collector, which routes traces and logs and exposes a Prometheus scrape endpoint.
- The initial local retention is 24 hours. Resource limits and the default SDK sampling policy remain subject to owner review after measurement.
- No change to the approved product architecture or experiment scope is proposed.

## Phase 2 closure and Phase 3 authorization

The owner accepted Phase 2 with documented limitations and authorized Phase 3 service dependency graph development. Grafana data-source query verification is deferred. Privacy/redaction verification is not tested and deferred. Both remain in the future verification backlog. Historical local and CI results retain their original scope. Independent assessment remains outstanding.
