# Faultline — Phase 0 review

## 1. Executive summary

Faultline is an evidence-first incident investigation and reliability lab. Its first complete demonstration connects a bundled application to telemetry, deterministic investigation and reproducible evaluation. AI explanation is optional.

**Verified** The supplied directory contains the 16-document baseline and no application implementation. The proposed modular control plane and separate demo application are consistent with the product's initial scope.

**Recommendation** Retain the proposed stack as the planning baseline, resolve the decisions below, and keep the first delivery focused on the Phase 1 demo. The baseline is conceptual and has not been validated by running software.

**Gate status** Awaiting owner review. Phase 0 is not approved. No application code was written, packages installed or tests executed.

## 2. Documentation review

All 16 Markdown documents, numbered 00–15, were read in full.

| Documents | Review outcome |
|---|---|
| 00–01 | Evidence, uncertainty, human review and a reproducible demo define the product. Market fit is an assumption. |
| 02 | Phases have gates and require human approval. Phase 8 permits early design exploration while final UI integration follows stable workflows. |
| 03–04 | Modular monolith, separate telemetry backends and separate demo services form the proposed baseline. Redis is conditional. |
| 05 | Entities and endpoint families are conceptual. Detailed payloads and lifecycle rules remain open. |
| 06 | Security and privacy requirements are documented. Independent security review remains outstanding. |
| 07 | Telemetry provenance, time windows and incomplete evidence are central to graph and incident semantics. |
| 08 | The interface prioritizes incident investigation, topology, evidence and honest data states. |
| 09 | Layered tests and versioned ground truth underpin evaluation. |
| 10 | Compose is the local target; resource use and deployment cost need measurement. |
| 11 | AI is optional, evidence-limited and separate from incident truth. |
| 12–13 | Human decisions and phase gates are explicit; the risk register contains provisional assumptions. |
| 14–15 | References inform original design, while project instructions reinforce the workflow. |

## 3. Repository audit

**Verified** The working directory contains one nested directory, `Faultline_Documentation_Pack/`, holding the 16 Markdown files. No source, manifests, lockfiles, container files, CI files or project configuration were found. Git reported that neither the current directory nor its parents are a repository. No Git initialization was performed. Git global configuration returned a user name and a default branch of `main`; these do not establish repository configuration.

| Tool | Observed availability |
|---|---|
| Git | 2.51.0.windows.1 |
| Python / py launcher | Python 3.14.0 |
| Node.js | 24.24.0 |
| npm | 11.21.3 via npm.cmd |
| uv | 0.12.17 |
| Docker / Compose / pnpm | Not found on PATH |
| pytest / ruff | Executables found on PATH; versions and project compatibility unverified |

The documents describe a future repository and match its absence as a greenfield starting point. Docker availability must be resolved before the Compose acceptance gate can be exercised. Installed runtimes do not establish framework compatibility.

## 4. Architecture assessment

**Verified** The documents specify separate product state and raw telemetry, a deterministic investigation engine, optional AI explanation and a separate demo environment. The diagram in 03 is logical rather than a deployment specification.

**Recommendations**
- Keep the control plane modular and introduce separate worker processes only when the workload requires them. Decide how pending work is represented and recovered before implementing asynchronous analysis.
- Resolve the timing of controlled experiments. Phase 1 requires disabled-by-default hooks, while Phase 6 introduces the full experiment lifecycle. Define the Phase 1 scope explicitly and defer the full controller to Phase 6.
- Reconcile the Phase 4 investigation UI with Phase 8 polish by delivering usable workflow screens in Phase 4 and final visual refinement later.
- Define time-window boundaries, duplicate handling and service identity before implementing graph and incident derivation. Partial traces and clock skew can change conclusions.
- Bound query windows and page results. Measure local resource use and latency before selecting caching or additional infrastructure.

The documentation describes experiments as restricted to registered, isolated demo services. The controller is not yet implemented or verified. Ground truth must remain separate from investigation inputs for evaluation to be meaningful.

## 5. Technology-stack assessment

**Recommendation** Use the documented Next.js, React, TypeScript, FastAPI, PostgreSQL and OpenTelemetry direction as the baseline for approval. Prometheus, Tempo and Loki serve distinct telemetry roles. NetworkX is proposed for in-process graph work. React Flow is proposed for topology; chart selection remains open.

**Unresolved** Pin supported runtime and dependency versions after compatibility checks. Select one package manager and lockfile per ecosystem. Confirm the local resource budget and whether all telemetry backends need to run simultaneously. Do not add Redis until a concrete queue or cache requirement is established. No dependencies were installed or verified in this audit.

## 6. Security and privacy assessment

**Scope limitation** The security and privacy requirements in 06 and associated documents were read. A security-focused assessment, vulnerability analysis or verification was not performed. A qualified owner or reviewer must assess the security baseline and approve the experiment isolation boundary before implementation.

The source documents require experiments to be limited to explicitly registered, isolated demonstration services, with bounded execution, stopping and cleanup. These are requirements, not verified properties of this workspace. No experiment was run.

## 7. Frontend assessment

**Verified** The baseline asks for an original dark-first interface, clear evidence inspection, directed topology, purposeful motion and responsive, accessible states. The references are design influences, not templates.

**Recommendation** Organize the incident workspace around a timeline, affected service paths and a selectable evidence panel. Use restrained graphite surfaces and select a single accent through visual exploration. Pair color with text or symbols, provide keyboard access and respect reduced motion. Represent unknown, stale, partial and unavailable data explicitly. Keep product and public-site work distinct.

**Unresolved** Choose charting after identifying the needed time-series interactions and accessible alternatives. Validate topology layout and narrow-screen behavior with representative graph sizes. No design prototype or live reference-site review was performed.

## 8. Testing and evaluation assessment

**Recommendation** Map P0 work to observable tests as each phase is delivered. The following is a proposed coverage map, not executed evidence.

| Capability | Component / data | Planned verification |
|---|---|---|
| Demo journey | Demo services and seed data | Clean startup, normal request and restart integration tests |
| Telemetry | Collector and signal adapters | Cross-service trace correlation, delayed and duplicate events |
| Topology | Service and edge observations | Deterministic directed edges, cycles and partial traces |
| Investigation | Incident, evidence and candidate records | Rule/window unit tests, conflicting evidence and inconclusive outcomes |
| Experiments | Experiment records and controller | Owner-reviewed acceptance checks for registered demo scope, stop and cleanup |
| Evaluation | Versioned scenarios and evaluation runs | Repeat runs, scoring calculations and incomplete results |
| AI explanation | Optional adapter and evidence package | Mocked unavailable provider, invalid output and evidence references |
| Web workflows | Incident, topology and evaluation views | Keyboard, responsive and empty/stale/error state tests |

Freeze scenario and algorithm versions, define denominators for metrics and report failed or inconclusive runs. Do not present ranking scores as probabilities without calibration. No tests ran because no implementation exists.

## 9. Risks and unresolved questions

| Risk or question | Consequence |
|---|---|
| Multiple demo service candidates | Excess operational complexity or an unconvincing request path |
| Local telemetry resource use | Startup or performance may be poor on the documented 16 GB machine |
| Conceptual API contracts | Inconsistent clients and migrations if lifecycle and pagination semantics remain undefined |
| Telemetry gaps and clock skew | Misleading timelines or rankings |
| Ground-truth leakage into investigation | Invalid evaluation results |
| External AI cost and data handling | Optional feature may be unsuitable for hosted telemetry |
| Unspecified hosting budget and audience | Deployment choices cannot yet be finalized |
| Unvalidated customer assumption | Product positioning remains a hypothesis |

Before implementation, clarify incident lifecycle transitions, evidence reference lifetime and provenance, time-range conventions, pagination, idempotency expectations and versioning. Specify endpoint request/response schemas and error codes. Baseline performance budgets require measurements on the chosen environment.

## 10. Recommended repository structure

Proposed layout for owner review only. No directories below were created.

```text
docs/project/              supplied baseline
docs/adr/                  reviewed decisions
docs/                  operational and phase reports
apps/web/                  Next.js application
apps/api/                  modular FastAPI control plane
demo/                      demo service contracts and seed data
infra/compose/             local environment definitions
infra/telemetry/           collector and backend configuration
tests/                     cross-component and end-to-end checks
.github/workflows/         CI definitions
```

Keep module-local tests alongside their modules where practical. Establish agent instructions from document 12 after owner review. The current pack can remain in place until the repository layout is approved.

## 11. Decisions requiring owner approval

1. Approve the modular monolith, separate demo application and documented stack as the initial baseline.
2. Select the smallest useful demo service set and request journey, and clarify Phase 1 hooks versus Phase 6 experiments.
3. Decide local identity scope and when multi-workspace access enters delivery.
4. Approve synchronous versus queued analysis for initial phases and the conditions for adding Redis.
5. Approve the evidence schema, service identity rules, API conventions and initial detection thresholds after detailed specification.
6. Confirm runtime versions, package managers, telemetry backend versions, resource budgets and retention after compatibility and environment checks.
7. Approve the frontend information architecture and visual exploration direction; defer chart library selection until data needs are confirmed.
8. Decide whether AI remains disabled initially and who approves provider data handling before enablement.
9. Review the experiment boundary and security baseline with a qualified reviewer before implementation.
10. Decide whether hosted deployment is in scope, including audience, budget and provider selection.
11. Approve agent instructions, evaluation protocol and phase-gate ownership.

## 12. Phase 1 readiness assessment

| Phase 0 gate | Status |
|---|---|
| No unresolved critical architecture contradiction | Open — timing and scope decisions require owner review |
| Every P0 feature maps to component, data model and test | Provisional — capability mapping above; detailed contract review remains |
| Fault-injection boundaries explicit | Documented as requirements; independent review outstanding |
| Agent instructions and definition of done agreed | Awaiting owner approval |
| Human owner approval | Pending |

Phase 1 has not begun. After explicit approval, the next phase is the reproducible demo application, subject to its own scope and acceptance gate.

## Audit record

Commands inspected directory contents, read Markdown files, queried Git status and configuration, checked tool availability and printed runtime versions. The PowerShell profile and npm script were blocked on initial invocation; a no-profile shell and npm.cmd provided the version checks. No application tests, builds, installations or deployments were performed. This report is the only file created.
