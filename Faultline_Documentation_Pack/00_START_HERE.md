# Faultline — Start Here

**Document set:** Product and engineering baseline  
**Status:** Draft baseline for Phase 0 review  
**Rule:** Documentation only. Do not implement application code until Phase 0 is reviewed and accepted.

## 1. What Faultline is

Faultline is an incident investigation and reliability engineering platform for software teams. It helps engineers understand what failed, what was affected, which evidence supports likely causes, and whether their systems can be diagnosed reliably before a real incident.

The central product promise is:

> Turn application telemetry and controlled failure experiments into evidence-backed incident investigations that engineers can verify.

Faultline is not intended to be another generic monitoring dashboard or an AI chatbot that guesses at root causes.

## 2. The product's defining workflow

1. Run or connect an instrumented application.
2. Collect logs, metrics, traces and deployment/change events.
3. Build and maintain a service dependency view.
4. Detect an incident or start a controlled experiment.
5. Correlate evidence into a timeline.
6. Rank candidate causes with supporting and contradicting evidence.
7. Let an engineer inspect the evidence and record the actual root cause.
8. Evaluate the investigation against known ground truth in controlled scenarios.
9. Produce an incident report and reliability evaluation.

The first complete demonstration must use a reproducible demo application and known failure scenarios. Do not claim production-grade integrations before they exist.

## 3. Non-negotiable product principles

- Evidence before explanation. Every diagnosis must point to source evidence.
- Deterministic core first. AI may summarize and explain; it must not invent telemetry or silently decide truth.
- Explicit uncertainty. Show confidence, evidence coverage and alternative hypotheses.
- Safe experimentation. Failure injection is restricted to registered demo targets with strict limits and a kill switch.
- Secure by default. Tenant boundaries, authorization, secrets handling, input validation and auditability are architecture requirements.
- Measurable quality. Detection and diagnosis must be evaluated against reproducible ground truth.
- Useful empty states. The product must remain understandable with no data, partial data or unavailable providers.
- No fake functionality. Do not display controls, integrations, scores or metrics that do not work.
- Progressive complexity. The interface should reveal detail when needed without hiding important evidence.
- Human authority. Engineers can reject, correct or annotate an automated hypothesis.

## 4. Documentation index

| File | Purpose |
|---|---|
| `00_START_HERE.md` | Orientation and product principles |
| `01_PRODUCT_REQUIREMENTS.md` | Product brief, users, requirements and non-goals |
| `02_PHASE_PLAN_AND_GATES.md` | Phases, deliverables and acceptance gates |
| `03_SYSTEM_ARCHITECTURE.md` | Logical architecture and component boundaries |
| `04_TECH_STACK_AND_DECISIONS.md` | Proposed stack and architecture decision records |
| `05_DOMAIN_MODEL_AND_API_CONTRACTS.md` | Entities, data contracts and API conventions |
| `06_SECURITY_AND_PRIVACY.md` | Threat model and security requirements |
| `07_OBSERVABILITY_AND_RELIABILITY.md` | Telemetry, service graph and reliability semantics |
| `08_FRONTEND_UX_AND_VISUAL_SYSTEM.md` | Product UX, visual identity and motion direction |
| `09_TESTING_AND_EVALUATION.md` | Quality strategy, test matrix and evaluation metrics |
| `10_INFRASTRUCTURE_AND_OPERATIONS.md` | Local development, deployment and operations |
| `11_AI_BEHAVIOUR_AND_GOVERNANCE.md` | LLM boundaries, evidence grounding and privacy |
| `12_ENGINEERING_AND_AGENT_RULES.md` | Rules for OpenCode and human review |
| `13_RISKS_ASSUMPTIONS_AND_DECISIONS.md` | Known risks and decisions to validate |
| `14_RESEARCH_AND_DESIGN_REFERENCES.md` | External references and lessons |

## 5. How to use these files

- Put this folder in the root of the Faultline repository as `/docs/project/` or keep it as the project documentation root.
- Add the contents of `12_ENGINEERING_AND_AGENT_RULES.md` to the coding agent's project instructions after reviewing it.
- Add the whole documentation pack to the ChatGPT Project knowledge files.
- Ask the coding agent to inspect the documentation and repository, identify contradictions and missing decisions, and propose a Phase 0 implementation plan. It must not write application code yet.
- Human approval is required before each phase gate.

## 6. Definition of done for the overall project

Faultline is not complete merely because the dashboard renders. The project is complete when:

- The demo application generates real, correlated telemetry.
- A set of controlled failures can be run safely and repeatedly.
- Faultline detects and correlates those failures.
- Candidate root causes are evidence-backed and uncertainty is visible.
- AI output is grounded in the evidence supplied to it and can be disabled.
- Evaluation results are reproducible and generated from actual runs.
- Security, isolation, failure handling and operational checks pass.
- The UI is responsive, accessible, polished and honest about system state.
- Documentation explains setup, architecture, limitations, security and evaluation.
- A clean environment can reproduce the demo using documented instructions.

No software can be guaranteed to never break in production. The objective is to reduce risk through layered controls, automated verification, observability, staged rollout and tested recovery procedures.
