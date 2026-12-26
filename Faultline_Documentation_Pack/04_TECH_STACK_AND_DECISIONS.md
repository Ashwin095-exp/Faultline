# 04 — Technology Stack and Architecture Decisions

## 1. Proposed stack

The stack is a proposal to validate in Phase 0, not permission to add every technology immediately.

| Layer | Proposed technology | Reason |
|---|---|---|
| Web framework | Next.js + React + TypeScript | Strong ecosystem, routing, typed UI |
| Styling | Tailwind CSS + CSS variables | Consistent design tokens and rapid iteration |
| Motion | Motion for React (or CSS for simple transitions) | Intentional UI motion |
| Data visualization | React Flow for service graph; a chart library selected after requirements | Graph interaction and telemetry charts |
| API | Python + FastAPI | Typed request/response models and Python analysis ecosystem |
| Product database | PostgreSQL | Relational integrity and mature migrations |
| Cache/queue | Redis, only if justified | Background job coordination and caching |
| Telemetry | OpenTelemetry SDK + Collector | Vendor-neutral instrumentation and export |
| Metrics | Prometheus | Local metrics backend |
| Traces | Grafana Tempo | Trace storage/query for demo |
| Logs | Grafana Loki | Log storage/query for demo |
| Graph analysis | NetworkX initially | Simple, testable graph operations |
| Containers | Docker Compose | Reproducible local environment |
| CI | GitHub Actions | Automated quality gates |
| Tests | Pytest, API integration tests, Playwright, frontend unit tests | Layered verification |

## 2. Important stack boundaries

- OpenTelemetry is instrumentation and telemetry plumbing, not the storage backend itself.
- Prometheus, Tempo and Loki are supporting telemetry backends, not the Faultline product database.
- PostgreSQL stores product metadata, not every raw log line.
- NetworkX is an initial in-process graph tool, not a reason to introduce a graph database.
- Redis is optional; do not add it before a real queue/cache use case appears.
- An LLM provider is optional and external to the deterministic investigation engine.
- Use a single package manager and lockfile per ecosystem.
- Pin dependencies and update them through reviewed changes.

## 3. Architecture decision records

### ADR-001 — Modular monolith for Faultline API
**Decision:** Start with one FastAPI application divided into clear modules.  
**Reason:** The product is early; a modular monolith reduces deployment and debugging overhead.  
**Revisit when:** Independent scaling, ownership or security isolation is demonstrably required.

### ADR-002 — Separate demo application from Faultline control plane
**Decision:** Demo services run as separate containers and communicate through explicit service contracts.  
**Reason:** They generate realistic distributed telemetry and provide safe experiment targets.  
**Constraint:** Faultline's experiment controller can only target registered demo services.

### ADR-003 — OpenTelemetry as telemetry standard
**Decision:** Instrument with OpenTelemetry APIs/SDKs and export through a Collector.  
**Reason:** Avoid vendor lock-in and standardize traces, metrics and logs.  
**Constraint:** Define a controlled attribute schema; avoid high-cardinality or sensitive attributes.

### ADR-004 — Evidence-first deterministic investigation
**Decision:** Detection and candidate ranking must work without AI.  
**Reason:** Reproducibility, explainability, lower operating cost and graceful degradation.  
**Constraint:** Scores must be documented and evaluated; do not label heuristic scores as calibrated probabilities.

### ADR-005 — Provider-neutral AI adapter
**Decision:** Define a provider interface and structured output contract.  
**Reason:** Provider access, price and quota can change.  
**Constraint:** Never couple the core investigation engine to a single model vendor.

### ADR-006 — No Kubernetes in MVP
**Decision:** Use Docker Compose for local demonstration.  
**Reason:** Kubernetes adds complexity without proving the core product value.  
**Revisit when:** Deployment requirements or experiments genuinely need orchestration.

### ADR-007 — PostgreSQL as product system of record
**Decision:** Store workspaces, incidents, experiments, evaluation metadata and audit events in PostgreSQL.  
**Reason:** Relational constraints and transactional consistency.  
**Constraint:** Use migrations, foreign keys and tenant scoping.

### ADR-008 — Real data in product views
**Decision:** Charts and status panels must be populated from actual backend data or clearly labelled demo fixtures.  
**Reason:** Trust and evaluation integrity.  
**Constraint:** No hardcoded fake success rates or fabricated live activity.

## 4. Dependency governance

- Use lockfiles and reproducible installs.
- Review dependency maintenance and license.
- Avoid unnecessary packages for trivial functionality.
- Run dependency and container vulnerability scans in CI.
- Update dependencies regularly in small batches.
- Pin container images to explicit versions; use digests for release-critical images where practical.
- Document why a new infrastructure component is necessary.
