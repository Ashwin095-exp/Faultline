# 01 — Product Requirements Document

## 1. Product summary

**Name:** Faultline  
**Category:** Incident investigation and reliability engineering platform  
**Primary audience:** Small engineering teams building and operating distributed web applications  
**Initial product mode:** Self-contained reliability laboratory using a bundled demo application  
**Future mode:** Connect external applications that export standard telemetry, subject to explicit integration and security design.

### Product problem

When an application fails, engineers may need to inspect multiple telemetry sources and reconstruct a timeline manually. The presence of logs, metrics and traces does not automatically provide a reliable explanation. Dependency relationships, recent changes, incomplete telemetry and misleading correlations complicate diagnosis.

Faultline aims to reduce the work required to move from an observed symptom to a defensible, evidence-backed investigation.

### Product thesis

A useful incident tool should not merely display telemetry or generate a plausible paragraph. It should show:
- What changed.
- What symptoms were observed.
- Which services and dependencies were affected.
- Which hypotheses are plausible.
- What evidence supports or contradicts each hypothesis.
- What remains unknown.
- How accurately the investigation performed against known ground truth.

## 2. Target users and jobs-to-be-done

### Primary user: application engineer / on-call developer
Needs to:
- Understand an incident quickly.
- Identify the affected service and dependency path.
- Inspect trace, metric and log evidence without switching tools repeatedly.
- Separate root cause from downstream symptoms.
- Record investigation decisions and remediation.

### Secondary user: engineering lead / reliability owner
Needs to:
- Understand recurring failure patterns.
- Assess observability coverage.
- Compare diagnosis performance across experiments.
- Identify fragile dependencies and operational risks.
- Share a clear incident report.

### Initial customer assumption

Small engineering teams that operate several services but do not have a dedicated SRE team may value a guided investigation and reliability evaluation workflow.

This is a hypothesis, not validated market evidence. Validate it with interviews and competitor analysis before claiming product-market fit.

## 3. Core user journeys

### Journey A — First-run demo
1. User opens Faultline.
2. User sees a concise explanation of what the environment contains.
3. User starts the local demo environment.
4. Health checks show which components are ready.
5. Synthetic traffic begins.
6. Service topology and telemetry populate.
7. User can trigger a permitted scenario.

Success: a first-time user can reach a visible, understandable telemetry state without editing configuration manually.

### Journey B — Investigate an incident
1. User opens an incident from the incident list.
2. User sees severity, status, time window and affected services.
3. A timeline presents correlated events.
4. The service graph highlights affected paths.
5. Candidate causes are ranked with evidence links.
6. User opens a candidate and inspects supporting and contradicting evidence.
7. User confirms, rejects or annotates a hypothesis.
8. User exports or shares a report.

Success: the engineer can explain why a candidate cause was ranked and can trace each claim to evidence.

### Journey C — Run a controlled reliability experiment
1. User selects a registered demo target.
2. User selects an allowed scenario and bounded parameters.
3. The system displays scope, expected effect, duration and rollback behaviour.
4. User explicitly confirms the experiment.
5. The experiment runs with a visible countdown and stop control.
6. Telemetry and service health update.
7. The experiment ends or is stopped automatically.
8. The system compares observed results with the scenario's expected behaviour.

Success: no unregistered target can be selected; the experiment has strict limits and can be stopped.

### Journey D — Review evaluation
1. User selects an evaluation suite.
2. Faultline executes or loads reproducible scenario results.
3. Results show detection latency, root-cause ranking quality, false positives and evidence coverage.
4. The user can inspect each scenario, expected cause and actual diagnosis.
5. The report clearly identifies failed and inconclusive runs.

Success: metrics are calculated from actual scenario records, not hardcoded values.

## 4. Functional requirements

Priorities: **P0 = required for first complete demo**, **P1 = important follow-up**, **P2 = future capability**.

### Workspace and access
- P0: Provide a local single-workspace experience with a clear boundary between demo and real integrations.
- P1: Support authenticated users, multiple workspaces and role-based access.
- P1: Maintain an auditable record of privileged actions.
- P2: Support organization-level administration and enterprise identity providers.

### Telemetry
- P0: Ingest OpenTelemetry-compatible traces, metrics and logs from the bundled demo.
- P0: Preserve trace IDs, span IDs, service names, timestamps and resource attributes where available.
- P0: Handle missing, delayed, duplicated and out-of-order events.
- P0: Display telemetry freshness and ingestion errors.
- P1: Support additional external OpenTelemetry sources.
- P2: Add more integrations only after a stable connector contract exists.

### Service topology
- P0: Derive a service dependency graph from observed trace relationships.
- P0: Display edge direction and observed traffic or dependency evidence.
- P0: Distinguish observed dependencies from inferred or stale dependencies.
- P1: Show dependency health and incident impact propagation.
- P2: Support historical graph comparison.

### Incident management
- P0: Create incidents from deterministic rules or explicit scenario triggers.
- P0: Group relevant events into a time-bounded incident.
- P0: Provide a correlated timeline.
- P0: Rank candidate causes using explainable deterministic evidence.
- P0: Link evidence to its source record or query.
- P0: Display uncertainty and alternative hypotheses.
- P1: Add user notes, status transitions and ownership.
- P1: Detect duplicate or related incidents.
- P2: Add integrations for external incident-management tools.

### Controlled experiments
- P0: Provide a fixed catalogue of safe failure scenarios against the demo environment only.
- P0: Enforce allowlisted targets, duration limits, concurrency limits and resource bounds.
- P0: Require explicit user confirmation.
- P0: Provide an emergency stop and automatic cleanup.
- P0: Record experiment configuration, timestamps and outcome.
- P1: Add repeatable experiment suites.
- P2: Consider additional failure types only after safety review.

### AI assistant
- P0: AI explanation is optional and can be disabled.
- P0: The model receives a bounded, structured evidence package rather than unrestricted database access.
- P0: Every factual claim must reference evidence IDs or be marked as an interpretation.
- P0: Show model/provider status and gracefully handle missing keys, rate limits and outages.
- P1: Allow the user to ask follow-up questions scoped to a selected incident.
- P2: Add configurable providers after the provider adapter is stable.

### Evaluation
- P0: Maintain a versioned scenario catalogue with expected ground truth.
- P0: Calculate metrics from actual results.
- P0: Report inconclusive cases rather than forcing a diagnosis.
- P0: Make evaluation runs reproducible.
- P1: Compare algorithm versions.
- P2: Add benchmark export and CI regression thresholds.

## 5. Non-functional requirements

### Security
- Deny by default; least privilege for users, services and automation.
- Validate all inputs at trust boundaries.
- Protect credentials and signing keys; never commit secrets.
- Enforce authorization on the server for every protected operation.
- Use secure session handling and CSRF protections where applicable.
- Apply rate limits and request size limits.
- Prevent SSRF and arbitrary network access from integrations.
- Treat telemetry, log content and model output as untrusted data.
- Maintain audit events for sensitive operations.
- Keep demo fault injection isolated from arbitrary external systems.

### Reliability
- Health and readiness checks must be distinct.
- Timeouts and bounded retries must be explicit.
- Background jobs must be idempotent where possible.
- Partial telemetry failure must not crash the entire UI.
- Missing data must be shown as missing, not interpreted as zero.
- The application must recover cleanly after a component restart.

### Performance
- Establish baseline measurements before optimization.
- Paginate or window large event lists.
- Avoid loading entire telemetry histories into the browser.
- Use server-side filtering and bounded query ranges.
- Keep graph rendering responsive for the expected demo graph size.
- Define budgets in Phase 0 after measuring the chosen environment.

### Accessibility and UX
- Keyboard navigation for core workflows.
- Visible focus states and semantic labels.
- Sufficient contrast.
- Respect reduced-motion preferences.
- Do not use color alone to communicate severity or state.
- Provide loading, empty, error, stale and partial-data states.

### Maintainability
- Explicit module boundaries.
- Typed API contracts.
- Database migrations.
- Automated tests and CI.
- Structured logs and correlation IDs.
- Architecture decisions recorded in ADRs.
- No unexplained global state or hidden cross-service coupling.

## 6. Non-goals for the first release

- Full enterprise observability replacement.
- Kubernetes orchestration.
- Arbitrary production chaos engineering.
- Autonomous remediation or automatic production changes.
- Training a custom foundation model.
- Claims of guaranteed root-cause correctness.
- A broad plugin marketplace.
- Every possible cloud provider integration.
- Compliance certification or claims of compliance without an audit.

## 7. Product success criteria

The first complete demo should prove:
1. A user can start the environment using documented steps.
2. The demo generates correlated traces, metrics and logs.
3. A known failure creates measurable symptoms.
4. Faultline detects and investigates the failure.
5. The leading diagnosis is supported by inspectable evidence.
6. The evaluation engine scores the result against scenario ground truth.
7. A user can inspect a full incident without relying on AI.
8. The experiment cannot target an arbitrary external service.

Do not set numerical success claims until baseline experiments have been run and the evaluation protocol is frozen.
