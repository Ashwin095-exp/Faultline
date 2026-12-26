# Faultline

Faultline is an evidence-first incident investigation and reliability engineering platform for software teams. The planned first demonstration uses a bundled application to produce telemetry, investigate known failures and evaluate diagnosis quality against recorded ground truth.

The deterministic investigation workflow is the core product. Optional AI explains bounded evidence and does not determine incident truth.

## Current stage

Phase 0 documentation and repository setup. Application development has not started. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current gate and [DECISION_LOG.md](DECISION_LOG.md) for pending decisions.

## Documentation

- [Start here](Faultline_Documentation_Pack/00_START_HERE.md)
- [Product requirements](Faultline_Documentation_Pack/01_PRODUCT_REQUIREMENTS.md)
- [Phase plan and gates](Faultline_Documentation_Pack/02_PHASE_PLAN_AND_GATES.md)
- [System architecture](Faultline_Documentation_Pack/03_SYSTEM_ARCHITECTURE.md)
- [Technology decisions](Faultline_Documentation_Pack/04_TECH_STACK_AND_DECISIONS.md)
- [Full documentation pack](Faultline_Documentation_Pack/)
- [Phase 0 review](PHASE_0_REVIEW.md)

## Development

There is no application or installation procedure yet. Follow the phase gates and obtain explicit owner approval before beginning Phase 1. Keep documentation, decisions and status current as milestones are approved and completed.

## GitHub workflow

- Commit and push important documentation changes and completed implementation milestones, including meaningful tests.
- Record approved architecture decisions in the decision log with their rationale and approval details.
- Update the README and project status as the project changes.
- Use descriptive commits and preserve the shared history. Never force-push.
- Keep credentials, local environment secrets, temporary debugging files and generated artifacts out of commits.
