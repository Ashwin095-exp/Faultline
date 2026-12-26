# 07 — Observability and Reliability Design

## 1. Telemetry model

Use the three standard telemetry signals:

- **Traces:** the path of a request across services; spans represent timed operations.
- **Metrics:** numeric measurements over time, such as request rate, error ratio and latency.
- **Logs:** timestamped event records that explain what happened.

Correlate signals using trace IDs, span IDs, service identity and timestamps where available.

## 2. Instrumentation requirements

Every demo service should emit:
- Service name and version.
- Environment.
- Request count.
- Error count.
- Request duration histogram.
- Dependency call duration and outcome.
- Trace context propagation.
- Structured application logs.
- Health/readiness state.

Do not use unbounded identifiers such as user IDs, request IDs or raw URLs as metric labels. High-cardinality labels can exhaust memory and degrade the metrics backend.

## 3. OpenTelemetry conventions

- Use consistent resource attributes.
- Propagate W3C Trace Context across service boundaries.
- Use semantic conventions where appropriate.
- Configure sampling intentionally and document it.
- Ensure telemetry export failures do not crash the application.
- Use bounded batch queues and retry policies.
- Avoid sensitive data in span attributes and events.
- Monitor Collector queue/drop/export health.

## 4. Service graph semantics

A graph edge must carry:
- Source service.
- Destination service.
- Observation window.
- Evidence source (trace/span relationship).
- Request count or observation count if available.
- Error/latency summary if supported.
- Last observed timestamp.
- Confidence/provenance classification.

Distinguish:
- **Observed:** directly supported by traces.
- **Inferred:** derived from a documented heuristic.
- **Stale:** observed previously but not recently.
- **Unknown:** insufficient evidence.

Do not show an edge as fact when it is only inferred.

## 5. Incident detection principles

Start with explainable rules:
- Error-rate threshold sustained over a minimum window.
- Latency threshold sustained over a minimum window.
- Service health transition.
- Dependency failure or timeout increase.
- Sudden traffic change where a baseline exists.

Every rule needs:
- Input signal.
- Window and aggregation.
- Threshold or baseline method.
- Minimum sample count.
- Cooldown/deduplication policy.
- Severity mapping.
- Known failure modes.
- Unit tests and scenario tests.

Avoid alert storms by grouping related symptoms and applying cooldowns. Keep raw events available for inspection.

## 6. Correlation and root-cause hypotheses

Candidate ranking may consider:
- Temporal precedence.
- Dependency direction.
- Error propagation.
- Latency propagation.
- Change/deployment proximity.
- Service health transition.
- Repeated co-occurrence across scenarios.
- Contradicting evidence.

A score is not automatically a probability. Document feature weights and algorithm version. Do not infer causality from correlation alone.

Each candidate should show:
- Why it was considered.
- Supporting evidence.
- Contradicting evidence.
- Missing evidence.
- Ranking method version.
- Uncertainty label.

## 7. Reliability and resilience requirements

- Timeouts for network and database operations.
- Bounded retries; retry only operations safe to retry.
- Exponential backoff with jitter where appropriate.
- Idempotency for state-changing operations that may be retried.
- Circuit breakers only where their behaviour is understood and tested.
- Graceful degradation when telemetry or AI is unavailable.
- Health/readiness checks.
- Controlled shutdown and cleanup.
- Backpressure for ingestion and worker queues.
- Explicit retention and storage limits.

## 8. Fault experiment catalogue

Each scenario definition must include:
- Scenario ID and version.
- Description and hypothesis.
- Allowed target service(s).
- Parameter schema and limits.
- Maximum duration.
- Maximum concurrent experiments.
- Expected symptoms.
- Ground-truth cause.
- Cleanup procedure.
- Stop conditions.
- Safety classification.

Initial scenarios should be deterministic and bounded. Prefer application-level simulation (e.g. controlled delay) before host-level resource stress.

## 9. Operational dashboards

The Faultline operator view should monitor:
- API request rate, latency and errors.
- Worker queue depth and job age.
- Database connection pool and query latency.
- Telemetry ingestion rate, lag and drops.
- Backend health.
- LLM provider latency/error/rate-limit state.
- Experiment active count and cleanup failures.
- Storage usage and retention.

Faultline must monitor its own health separately from the demo application's health.

## Phase 2 implementation record

The [Phase 2 plan](../docs/PHASE_2_IMPLEMENTATION_PLAN.md) describes the demo instrumentation, Collector pipelines and local verification. Graph construction and investigation remain later phases.
