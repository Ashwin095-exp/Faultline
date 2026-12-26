# Phase 1 implementation plan

## Objective and scope

Deliver a reproducible local demo application that supports a normal order journey across an API gateway, order service, inventory service, payment simulator and PostgreSQL. This phase establishes service contracts, deterministic seed data, health and readiness checks, communication, integration tests and Compose startup. The Faultline control plane and final frontend are outside this slice.

The owner approved the architecture recorded in the decision log. The detailed contracts and database layout below are implementation proposals and can be revised through review.

## Proposed layout

- `demo/` — demo services and shared packaging.
- `demo/db/` — versioned demo schema and deterministic seed data.
- `demo/tests/` — service and integration tests.
- `infra/compose/` — local Compose definition.
- `docs/adr/` — approved architecture decisions.
- `docs/` — phase plans and operational guidance.

## Service responsibilities

| Service | Responsibility | Data ownership |
|---|---|---|
| API gateway | Entry point for the demo order journey; forwards to order service | No persistent business data |
| Order service | Coordinates order creation and status | Orders and order lines |
| Inventory service | Looks up stock and manages reservations | Inventory and reservations |
| Payment simulator | Produces deterministic simulated payment outcomes | Simulation results associated with orders |
| PostgreSQL | Local relational persistence | Separate logical ownership by service |

The local demo may share one PostgreSQL instance. Services should not read each other's tables directly. Reservation and payment consistency, idempotency and recovery need explicit handling when the full journey is implemented.

## Normal request flow

```text
Client -> Gateway -> Order service
                       |-> Inventory service -> PostgreSQL
                       |-> Payment simulator -> PostgreSQL
                       |-> PostgreSQL (order state)
Client <- Gateway <- Order result
```

An order for a seeded item is created, stock is reserved and the simulator returns a result. The order service records the outcome. Define compensation for unsuccessful payment and duplicate requests before implementing the full write flow.

## Proposed API contracts

All business endpoints use JSON under `/api/v1`. Each service exposes `GET /health/live` and `GET /health/ready`. The latter reflects required dependencies.

| Endpoint | Proposed contract |
|---|---|
| `GET /api/v1/inventory/{sku}` | Return SKU, name and available quantity; 404 for unknown SKU |
| `POST /api/v1/reservations` | Reserve a specified quantity for an order; return reservation state |
| `POST /api/v1/payments` | Submit an order ID and amount; return a simulated outcome |
| `POST /api/v1/orders` | Accept order lines; return order ID and state |
| `GET /api/v1/orders/{id}` | Return the recorded order and state |

The gateway exposes the order endpoints. Use explicit request and response schemas and the error envelope from the domain contract document. Define retry semantics and currency representation before implementing writes. Only the inventory read contract is included in the first slice.

## Database proposal

Use versioned SQL for the demo schema. Inventory items have a unique SKU, name and nonnegative available quantity. Order records and lines belong to the order service. Reservations belong to inventory and simulated payment records belong to the payment service. Use transactions for related state changes. Seed fixed SKUs and quantities for reproducibility. Future write flows require migration and recovery tests.

## Containers and resources

Compose will run PostgreSQL and each demo service. The first slice starts PostgreSQL and inventory only. Use a supported Python runtime and a pinned dependency lockfile. Keep telemetry backends and AI outside this first slice. The documented development machine has 16 GB RAM, so measure the full stack before setting resource budgets. Docker availability and clean-checkout startup remain to be verified.

## Security boundaries

The owner approved registered local demo targets only, disabled-by-default failure injection, bounded parameters, confirmation and emergency stop. Independent security review is required before actual experiment execution. This plan does not authorize running experiments. No experiment endpoint is part of the first slice.

## Testing strategy

Test schema validation, known and unknown inventory lookups, health and readiness responses, and database failure handling. Add a PostgreSQL integration test for seeded persistence and verify the Compose startup path when Docker is available. Later slices cover service calls, end-to-end order state, retries and restarts. Report skipped checks explicitly.

## First vertical slice

Implement the inventory read endpoint with a deterministic PostgreSQL seed, liveness/readiness endpoints, a minimal Compose definition and tests. Exercise the HTTP contract in-process and provide a database integration test. Document how to run the slice and its limitations. Commit only verified work and report any environment-dependent checks separately.

## First-slice verification

On 2026-12-26, `python -m pytest -q` in the locked demo environment returned 4 passed and 1 skipped. The PostgreSQL integration test was skipped because no test database was configured. The test client emitted a Starlette deprecation warning about its HTTP client dependency.

Docker was not available on PATH. Compose startup, container builds and PostgreSQL integration remain unverified. The Compose test profile is provided for verification on a Docker-capable machine. The full order journey and remaining services are pending.

## Order journey implementation

The gateway forwards `POST /api/v1/orders` and `GET /api/v1/orders/{id}` to the order service. Creation requires an `Idempotency-Key` and accepts lines with SKU and quantity plus an optional `payment_method` of `approved` or `declined`. Amounts use integer USD cents from inventory prices. An optional UUID `X-Request-ID` is propagated through the request path and returned in the response.

Inventory owns reservations and stock. Its reservation endpoint atomically checks and deducts stock, and its commit and release operations are repeatable. The payment simulator records one deterministic outcome per order ID. The order service persists a pending order before coordinating these operations and serializes retries for the same order. It records completion, insufficient inventory or payment decline. A decline releases the reservation.

When a dependency is unavailable or a response is lost, the order can remain pending. Retry the same key and payload to resume idempotent operations. There is no background recovery worker in this phase, so abandoned pending orders require operator attention. A changed payload with the same key returns a conflict. This is a local demonstration workflow, not a production payment system.

## Environment and verification

Docker and alternative container runtimes were not found on PATH or in the checked standard installation locations. WSL returned access denied and service enumeration was unavailable. No system software or configuration was changed. The Compose profile and `.github/workflows/phase1-demo.yml` provide a PostgreSQL-backed network test path.

Run `python -m pytest -q` from `demo/` for in-process checks. The PostgreSQL and network tests require the environment supplied by the Compose test profile. For a bounded normal traffic run, use `python traffic.py --run-id local-run-1 --count 5` from `demo/` in the project environment. Reusing the run ID replays the same orders.

Compose startup and restart recovery must be checked on a supported runtime before Phase 1 acceptance. Failure injection and experiment execution remain absent.

## Continuation verification

On 2026-12-26, `python -m pytest -q` returned 11 passed, 2 skipped and 1 warning. The skipped tests require PostgreSQL and a running gateway. The warning concerns the Starlette test client's HTTP dependency. Python compilation passed for the services and helper scripts.

The in-process journey exercises successful orders, duplicate keys, insufficient inventory, payment decline, unavailable dependencies and a lost payment response. The Compose test profile adds a real network journey and database assertions, including concurrent duplicate requests. The GitHub Actions workflow also checks order persistence across a restart.

Local Docker and PostgreSQL execution remain unavailable. The CI result is recorded below.

## CI acceptance evidence

The [Phase 1 demo run](https://github.com/Ashwin095-exp/Faultline/actions/runs/51945743998) for commit `3d579b96ef658ce46516a879ad9123fe9d5618b2` completed successfully. Compose built and started the services, the PostgreSQL/network suite reported 13 passed with one warning, and the persistence check passed after restarting the services.

Local Docker and PostgreSQL were unavailable. CI supplies the verified container and database path. The test-client deprecation warning remains. The demo uses request IDs for cross-service correlation; full telemetry instrumentation belongs to the next phase. Pending orders resume on a repeated request and have no automatic background recovery. The owner must review these limitations and approve the Phase 1 gate.
