# 03 — System Architecture

## 1. Architecture principles

- Start with a modular monolith for the Faultline control plane unless measured scale or isolation needs justify service decomposition.
- The demo application is intentionally distributed; Faultline itself does not need to be microservices.
- Separate telemetry storage from product metadata and investigation state.
- Use asynchronous processing for ingestion and analysis when work is expensive or bursty.
- Keep API contracts explicit and versioned.
- Make component failure visible and degrade gracefully.
- Keep failure injection isolated from the normal application control plane.

## 2. Logical architecture

```text
                         ┌──────────────────────────────┐
                         │          Web Client          │
                         │ Dashboard / Incident / Graph │
                         └──────────────┬───────────────┘
                                        │ HTTPS / JSON
                         ┌──────────────▼───────────────┐
                         │        Faultline API         │
                         │ Auth / RBAC / Validation     │
                         │ Workspace / Incident APIs    │
                         └──────┬───────────────┬───────┘
                                │               │
                    ┌───────────▼─────┐  ┌──────▼─────────────┐
                    │ Product Database│  │ Analysis Workers   │
                    │ PostgreSQL      │  │ Correlation / Rank │
                    └─────────────────┘  └──────┬─────────────┘
                                                │
                                  ┌─────────────▼────────────┐
                                  │ Evidence / Telemetry API │
                                  └─────────────┬────────────┘
                                                │
    ┌─────────────────────┐       ┌─────────────▼────────────┐
    │ Demo Microservices  │──────▶│ OpenTelemetry Collector  │
    │ API/Auth/Order/etc. │       └──────┬─────────┬──────────┘
    └─────────────────────┘              │         │
                                  ┌───────▼───┐ ┌───▼──────────┐
                                  │ Telemetry │ │ Telemetry    │
                                  │ Backends  │ │ Adapters     │
                                  └───────────┘ └──────────────┘

    ┌────────────────────────┐
    │ Experiment Controller  │
    │ Allowlist / Limits     │
    │ Stop / Cleanup         │
    └───────────┬────────────┘
                │ restricted control channel
                ▼
       Registered demo targets only

    ┌────────────────────────┐
    │ Optional LLM Provider  │
    │ Explanation only       │
    └────────────────────────┘
```

## 3. Main bounded contexts

### A. Product control plane
Owns:
- Users and sessions.
- Workspaces and roles.
- Incident metadata and lifecycle.
- Notes and annotations.
- Experiment metadata.
- Evaluation run metadata.
- Audit records.
- Configuration and feature flags.

It does not own raw high-volume telemetry.

### B. Telemetry plane
Owns:
- Ingestion and normalization.
- Trace, metric and log query adapters.
- Telemetry freshness and backend health.
- Resource/service identity normalization.
- Correlation identifiers.

Do not copy all telemetry into PostgreSQL by default. Store references and selected normalized evidence needed for investigation.

### C. Investigation engine
Owns:
- Detection rules.
- Time-window correlation.
- Service graph construction.
- Candidate cause generation and ranking.
- Evidence bundles.
- Explanation metadata.
- Evaluation interfaces.

The engine must be deterministic and testable without an LLM.

### D. Experiment controller
Owns:
- Scenario registry.
- Target allowlist.
- Parameter validation.
- Experiment lifecycle.
- Duration/concurrency caps.
- Stop and cleanup.
- Experiment audit events.

It must not accept arbitrary shell commands, arbitrary URLs or arbitrary container identifiers from the browser.

### E. AI explanation adapter
Owns:
- Provider selection.
- Request shaping.
- Redaction.
- Prompt versioning.
- Response validation.
- Provider health and error mapping.

It must not own incident truth or privileged actions.

### F. Web experience
Owns:
- Navigation and presentation.
- Query state and user interactions.
- Visualization of server-derived data.
- Loading, empty, stale, partial and error states.
- Accessibility and motion preferences.

It must not reimplement authorization or trust client-side permissions.

## 4. Initial deployment topology

For local development, use Docker Compose with a small number of containers:
- Web application.
- Faultline API.
- PostgreSQL.
- Redis only if background processing requires it.
- OpenTelemetry Collector.
- Prometheus.
- Tempo.
- Loki.
- Demo services.

Avoid adding Kafka, Kubernetes, service mesh, multiple databases or a complex event bus until a demonstrated requirement exists.

## 5. Data flow

1. A demo request enters the API gateway.
2. OpenTelemetry context propagates across service calls.
3. Services emit traces, metrics and structured logs.
4. Collector receives and exports telemetry to the relevant backends.
5. Faultline queries telemetry through bounded adapters.
6. Normalization creates a consistent evidence representation.
7. Detection and correlation produce an incident and candidate causes.
8. Candidate causes reference evidence IDs and source query metadata.
9. Optional AI receives a redacted evidence package.
10. UI renders incident state and evidence links.
11. Evaluation compares the investigation with isolated ground truth after the run.

## 6. Failure boundaries

- Telemetry backend unavailable: show telemetry degradation; preserve product API availability where possible.
- AI provider unavailable: show deterministic investigation and AI unavailable state.
- Worker unavailable: queue or mark analysis pending; do not show stale analysis as current.
- Database unavailable: fail closed for protected writes; return a safe service error.
- Experiment controller unavailable: do not start a new experiment.
- Browser disconnected during experiment: server-side duration and cleanup continue.
- Partial traces: mark evidence incomplete; do not infer missing spans as proof.

## 7. Scaling path

Scale only after measurement:
1. Profile API and query latency.
2. Add indexes and pagination.
3. Add caching for repeated graph/evidence queries with explicit invalidation.
4. Move expensive work to workers.
5. Partition or externalize high-volume evidence if necessary.
6. Separate services only when ownership, scaling or isolation benefits outweigh operational cost.

Do not design for imaginary millions of users at the expense of delivering a reliable first version.
