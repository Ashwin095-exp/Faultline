# 13 — Risks, Assumptions and Open Decisions

## 1. Current assumptions

These are provisional and must be validated:
- Initial users are small software teams and engineering students/independent developers operating distributed applications.
- The first release is a self-contained reliability laboratory.
- The bundled demo application is the first telemetry source.
- Docker Compose is sufficient for local development.
- The deterministic investigation engine is the core differentiator.
- AI explanation is optional.
- The project is initially developed by a small team or individual with coding-agent assistance.

## 2. Main risks

| Risk | Impact | Mitigation |
|---|---|---|
| Scope becomes too broad | Delayed delivery, incomplete product | Strict P0/P1/P2 scope and phase gates |
| Telemetry stack consumes too much RAM | Poor local development experience | Limit services, retention and resource use; measure early |
| Root-cause ranking is simplistic | Weak product credibility | Scenario ground truth, transparent heuristics and evaluation |
| AI hallucinates explanations | Loss of trust | Evidence IDs, schema validation, AI optional |
| Fault injection escapes demo boundary | Service damage or security incident | Allowlist, isolation, caps, kill switch, no arbitrary commands |
| Too many microservices | Debugging and operational complexity | Keep Faultline modular monolith; demo services only as needed |
| Generic UI | Weak differentiation | Product-specific topology, timeline and evidence interactions |
| Competitors already solve adjacent problems | Weak market positioning | Narrow target segment and validate unmet workflow |
| External LLM quota/cost changes | Feature unavailable or expensive | Provider adapter and deterministic fallback |
| Fake metrics undermine evaluation | Invalid claims | Reproducible protocol and ground-truth separation |

## 3. Decisions to make in Phase 0

- Exact number of demo services.
- Whether authentication is required for local MVP or introduced before hosted deployment.
- Whether to use a task queue in the first implementation.
- Exact telemetry backend versions and resource limits.
- Exact charting library after reviewing data needs.
- Exact graph visualization library and interaction requirements.
- Initial detection rules and threshold strategy.
- Evidence normalization schema.
- Initial scenario catalogue and safe parameter ranges.
- Whether the first hosted demo is public or private.
- AI provider and data handling policy, if enabled.
- Retention periods and privacy requirements.
- Target hosting provider and budget.

## 4. Market validation questions

Before claiming a commercial gap, interview engineers who have operated small distributed systems:
- How do they currently investigate incidents?
- Which tools do they use?
- Where do they lose time?
- What evidence is difficult to correlate?
- Do they run controlled failure experiments?
- What stops them from adopting chaos engineering?
- Would they use a self-contained reliability lab, a connected incident assistant, or neither?
- What would they pay for, if anything?
- Which existing tools already solve their problem adequately?

Record interview notes without presenting assumptions as findings.

## 5. Positioning guardrails

Do not claim:
- “First ever” or “never been done before.”
- “Guaranteed root cause.”
- “Prevents all outages.”
- “Enterprise-grade” without evidence.
- “Production-ready” before deployment and operational validation.
- “AI-powered autonomous SRE” if AI only summarizes evidence.

Preferred positioning:
“An evidence-first incident investigation and reliability lab that helps engineering teams understand failures and test how well their systems can be diagnosed.”

## 6. Change log

Update this section whenever a major product or architecture decision changes. Record date, decision, reason, alternatives considered and consequences.
