# Faultline

Faultline is an evidence-first incident investigation and reliability engineering platform for software teams. The planned first demonstration uses a bundled application to produce telemetry, investigate known failures and evaluate diagnosis quality against recorded ground truth.

The deterministic investigation workflow is the core product. Optional AI explains bounded evidence and does not determine incident truth.

## Current stage

Phase 1 is authorized and in progress. The first slice provides an inventory lookup. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current gate and [DECISION_LOG.md](DECISION_LOG.md) for approved decisions.

## Documentation

- [Start here](Faultline_Documentation_Pack/00_START_HERE.md)
- [Product requirements](Faultline_Documentation_Pack/01_PRODUCT_REQUIREMENTS.md)
- [Phase plan and gates](Faultline_Documentation_Pack/02_PHASE_PLAN_AND_GATES.md)
- [System architecture](Faultline_Documentation_Pack/03_SYSTEM_ARCHITECTURE.md)
- [Technology decisions](Faultline_Documentation_Pack/04_TECH_STACK_AND_DECISIONS.md)
- [Full documentation pack](Faultline_Documentation_Pack/)
- [Phase 0 review](PHASE_0_REVIEW.md)

## Development

The [Phase 1 plan](docs/PHASE_1_IMPLEMENTATION_PLAN.md) describes the full demo and the limits of the current slice. The gateway, order and payment services remain to be built.

## Run the inventory slice

With Docker Compose available, set `FAULTLINE_DEMO_DB_PASSWORD` in your environment to a local demo database password, then run from the repository root.

```sh
docker compose -f infra/compose/compose.yaml up --build -d inventory
curl http://127.0.0.1:8001/api/v1/inventory/DEMO-001
docker compose -f infra/compose/compose.yaml --profile test run --build --rm inventory-tests
docker compose -f infra/compose/compose.yaml down
```

The database seed runs when the Compose volume is first created. Liveness and readiness are available at `/health/live` and `/health/ready` on port 8001. Compose and PostgreSQL integration still require verification on a Docker-capable machine.

For in-process tests, use uv from `demo/` with `uv sync --locked` and `uv run --locked pytest -q`. The PostgreSQL test requires `TEST_INVENTORY_DATABASE_URL` pointing to a seeded database.

## GitHub workflow

- Commit and push important documentation changes and completed implementation milestones, including meaningful tests.
- Record approved architecture decisions in the decision log with their rationale and approval details.
- Update the README and project status as the project changes.
- Use descriptive commits and preserve the shared history. Never force-push.
- Keep credentials, local environment secrets, temporary debugging files and generated artifacts out of commits.
