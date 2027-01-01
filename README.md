# Faultline

Faultline is an evidence-first incident investigation and reliability engineering platform for software teams. The planned first demonstration uses a bundled application to produce telemetry, investigate known failures and evaluate diagnosis quality against recorded ground truth.

The deterministic investigation workflow is the core product. Optional AI explains bounded evidence and does not determine incident truth.

## Current stage

Phase 1 is accepted. The owner accepted Phase 2 with documented limitations and authorized Phase 3 service dependency graph development. Grafana query verification and privacy/redaction verification remain deferred. The demo includes a gateway, order service, inventory service and payment simulator. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current gate and [DECISION_LOG.md](DECISION_LOG.md) for approved decisions.

## Documentation

- [Start here](Faultline_Documentation_Pack/00_START_HERE.md)
- [Product requirements](Faultline_Documentation_Pack/01_PRODUCT_REQUIREMENTS.md)
- [Phase plan and gates](Faultline_Documentation_Pack/02_PHASE_PLAN_AND_GATES.md)
- [System architecture](Faultline_Documentation_Pack/03_SYSTEM_ARCHITECTURE.md)
- [Technology decisions](Faultline_Documentation_Pack/04_TECH_STACK_AND_DECISIONS.md)
- [Full documentation pack](Faultline_Documentation_Pack/)
- [Phase 0 review](PHASE_0_REVIEW.md)

## Development

The [Phase 1 plan](docs/PHASE_1_IMPLEMENTATION_PLAN.md) describes the demo contracts, recovery behaviour and verification limits.

## Run the demo

With Docker Compose available, set `FAULTLINE_DEMO_DB_PASSWORD` in your environment to a local demo database password, then run from the repository root.

```sh
docker compose -f infra/compose/compose.yaml up --build --wait gateway
curl -X POST http://127.0.0.1:8000/api/v1/orders -H "Content-Type: application/json" -H "Idempotency-Key: example-order-1" -d '{"lines":[{"sku":"DEMO-001","quantity":2}],"payment_method":"approved"}'
docker compose -f infra/compose/compose.yaml --profile test run --build --rm inventory-tests
docker compose -f infra/compose/compose.yaml down
```

The database seed and migrations run when the Compose volume is first created. For an existing volume from the inventory-only slice, apply the order migration before starting the gateway.

```sh
docker compose -f infra/compose/compose.yaml up -d postgres
docker compose -f infra/compose/compose.yaml exec -T postgres psql -U demo -d faultline_demo -v ON_ERROR_STOP=1 -f /migrations/002_order_journey.sql
```

The gateway exposes order creation and lookup. Inventory lookup is available on port 8001. Each service exposes `/health/live` and `/health/ready`. Reuse the same idempotency key and payload to retry an interrupted order. A changed payload with the same key returns a conflict.

The Compose test profile exercises the network journey against PostgreSQL. Local execution requires a working Docker Compose runtime.

For in-process tests, use uv from `demo/` with `uv sync --locked` and `uv run --locked pytest -q`. The PostgreSQL test requires `TEST_INVENTORY_DATABASE_URL` pointing to a seeded database.

## Telemetry

Start the demo with the telemetry overlay to collect traces, metrics and logs.

```sh
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml up --build --wait
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml --profile test run --build --rm inventory-tests
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml down
```

Grafana is available at `http://127.0.0.1:3000`. Prometheus, Tempo and Loki are available on ports 9090, 3200 and 3100 respectively. See the [Phase 2 plan](docs/PHASE_2_IMPLEMENTATION_PLAN.md) for the signal schema, resource limits and test details.

## Service dependency graph

With the telemetry stack running, start the control plane using the additional overlay.

```sh
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml -f infra/compose/control-plane.yaml up --build --wait control-plane
curl 'http://127.0.0.1:8080/api/v1/service-graph?window_minutes=60&limit=50'
curl 'http://127.0.0.1:8080/api/v1/service-graph/impact?service=inventory'
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml -f infra/compose/control-plane.yaml --profile graph-test run --build --rm control-plane-tests
docker compose -f infra/compose/compose.yaml -f infra/compose/telemetry.yaml -f infra/compose/control-plane.yaml down
```

The graph uses observed cross-service span relationships from Tempo. An empty or partial graph can reflect missing or sampled traces. See the [Phase 3 plan](docs/PHASE_3_IMPLEMENTATION_PLAN.md) for evidence limits and local tests.

## GitHub workflow

- Commit and push important documentation changes and completed implementation milestones, including meaningful tests.
- Record approved architecture decisions in the decision log with their rationale and approval details.
- Update the README and project status as the project changes.
- Use descriptive commits and preserve the shared history. Never force-push.
- Keep credentials, local environment secrets, temporary debugging files and generated artifacts out of commits.
