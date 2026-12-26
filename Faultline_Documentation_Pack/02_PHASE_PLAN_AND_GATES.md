# 02 — Delivery Phases and Acceptance Gates

## Operating rule

Build in vertical slices. Each phase must produce a runnable or verifiable result, tests, documentation and a phase report. Do not begin the next phase while a P0 acceptance criterion from the current phase is failing.

A coding agent must not mark a phase complete based only on files created or tests it did not execute.

## Phase 0 — Product and engineering foundation
**Purpose:** Resolve architecture and product ambiguity before implementation.

Deliverables:
- Reviewed PRD and non-goals.
- Architecture diagrams and component boundaries.
- Initial threat model and security baseline.
- Domain model and API conventions.
- Repository structure proposal.
- Local development and deployment plan.
- Testing and evaluation protocol.
- UI information architecture and visual direction.
- ADRs for material technology choices.
- Risk register and open questions.

Acceptance gate:
- No unresolved critical architecture contradiction.
- Every P0 feature maps to a component, data model and test.
- Fault-injection safety boundaries are explicit.
- Agent instructions and definition of done are agreed.
- Human owner approves Phase 0.

No application code in this phase.

## Phase 1 — Demo distributed application
**Purpose:** Create a reproducible application that can generate realistic service interactions.

Initial service candidates:
- API gateway / edge entry point.
- Identity service.
- Order service.
- Payment simulator.
- Inventory service.
- PostgreSQL database.

Keep the number of services small. Do not split services merely to make the architecture diagram look impressive.

Deliverables:
- Service contracts and request flows.
- Containerized local environment.
- Deterministic seed data.
- Synthetic traffic generator.
- Health and readiness endpoints.
- Controlled, deterministic failure hooks behind safe configuration.
- Integration tests for normal and failure paths.

Acceptance gate:
- A clean checkout can start the demo using documented instructions.
- Normal user journey works end-to-end.
- Service-to-service requests are traceable.
- Restarting a service does not corrupt demo state.
- Failure hooks are disabled by default and cannot affect external targets.

## Phase 2 — Telemetry and observability foundation
**Purpose:** Generate and collect useful telemetry.

Deliverables:
- OpenTelemetry instrumentation.
- Collector configuration.
- Trace backend, metrics backend and log backend.
- Consistent service/resource attributes.
- Trace/log correlation.
- Telemetry health and freshness indicators.
- Retention and local resource limits.

Acceptance gate:
- A known request can be followed across services through a trace.
- Logs include correlation identifiers where supported.
- Metrics distinguish request rate, errors and latency.
- Missing telemetry is surfaced.
- Collector/backend restarts recover without manual data corruption.

## Phase 3 — Service dependency intelligence
**Purpose:** Build an evidence-derived service graph.

Deliverables:
- Dependency extraction from observed traces.
- Graph data model.
- Directed graph visualization.
- Edge evidence and observation window.
- Stale/unknown dependency states.
- Impact traversal for incident context.

Acceptance gate:
- Graph edges can be traced to observed evidence.
- The UI distinguishes observed from inferred relationships.
- A missing service or partial trace does not crash graph generation.
- Cycles and repeated edges are handled.
- Graph output is deterministic for the same input dataset.

## Phase 4 — Incident detection and investigation engine
**Purpose:** Turn symptoms and telemetry into transparent investigations.

Deliverables:
- Incident lifecycle and schema.
- Initial deterministic detection rules.
- Time-window correlation.
- Deployment/change event ingestion for the demo.
- Evidence timeline.
- Candidate root-cause ranking.
- Supporting and contradicting evidence.
- Uncertainty and insufficient-evidence states.
- Investigation API and UI.

Acceptance gate:
- Known scenarios produce expected incident records.
- A symptom is not automatically labelled as a root cause.
- Every candidate cause includes evidence references and scoring explanation.
- Missing or conflicting evidence can produce an inconclusive result.
- No LLM is required for core detection or ranking.

## Phase 5 — AI-assisted explanation
**Purpose:** Make the evidence easier to understand without delegating truth to a model.

Deliverables:
- Provider-neutral LLM adapter.
- Structured evidence package.
- Prompt/version management.
- Output schema validation.
- Evidence citation validation.
- Redaction and data-minimization layer.
- Timeout, retry, rate-limit and fallback handling.
- AI-disabled mode.

Acceptance gate:
- Core investigation works with no provider key.
- AI cannot write to the evidence store or change incident state.
- Unsupported claims are rejected or marked unverified.
- Model outage does not break the incident page.
- Logs and secrets are not sent to the model without an explicit approved policy.

## Phase 6 — Controlled failure laboratory
**Purpose:** Safely test whether Faultline can detect and diagnose known failures.

Initial scenario catalogue:
- Elevated service latency.
- Controlled service unavailability.
- Database query delay or bounded connection exhaustion simulation.
- Increased error rate.
- Dependency timeout.
- Resource pressure only if safe and bounded in the local environment.

Deliverables:
- Scenario registry.
- Target allowlist.
- Parameter validation.
- Explicit confirmation.
- Duration and concurrency caps.
- Stop control and automatic cleanup.
- Experiment event log.
- Ground-truth metadata isolated from the diagnosis engine.

Acceptance gate:
- Only registered demo targets can be selected.
- Scenario parameters are validated server-side.
- Stop and cleanup work after client disconnect.
- A failed experiment leaves the environment recoverable.
- Ground truth is not exposed to the investigator before evaluation.

## Phase 7 — Evaluation, hardening and release
**Purpose:** Prove what works, disclose limitations and prepare a reliable demonstration.

Deliverables:
- Frozen evaluation dataset and protocol.
- Repeated scenario runs.
- Detection and diagnosis metrics.
- Regression tests.
- Security checks and dependency review.
- Performance profiling.
- Accessibility review.
- Backup/restore and recovery checks.
- Deployment configuration.
- User and operator documentation.
- Demo script and known limitations.

Acceptance gate:
- Results are reproducible from documented commands.
- All P0 tests pass in CI.
- No unresolved critical/high security finding without an approved mitigation.
- Deployment health checks and rollback path are documented.
- No placeholder metrics or fabricated success claims remain.
- A fresh user can follow the setup and demo instructions.

## Phase 8 — Frontend product polish and public launch surface
This phase can run in parallel with earlier phases only for design exploration and component foundations. Final integration occurs after APIs and workflows stabilize.

Deliverables:
- Public product website.
- Authenticated application shell.
- Incident workspace.
- Service topology view.
- Experiment control interface.
- Evaluation workspace.
- Responsive states and accessibility.
- Motion and interaction polish.
- Real product screenshots/demo walkthrough.

Acceptance gate:
- Every visible action works or is clearly disabled with an explanation.
- UI states match backend truth.
- No fabricated chart data outside clearly labelled demo fixtures.
- Motion respects reduced-motion settings.
- Core journeys work on desktop and supported mobile widths.

## Phase control template

For every phase, the agent must provide:
1. Scope completed.
2. Files changed.
3. Architecture decisions made.
4. Tests added.
5. Exact test commands executed.
6. Test results and failures.
7. Security implications.
8. Known limitations.
9. Acceptance criteria checklist.
10. Proposed next phase.

Human approval is required before phase transition.
