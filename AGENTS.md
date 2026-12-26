# Faultline agent instructions

## Scope and decisions

- Read the project documentation and inspect the repository before changes.
- Follow the approved decisions in `DECISION_LOG.md` and `docs/adr/`. Ask the owner before material changes to architecture, data ownership, interfaces or scope.
- Work in small, verifiable vertical slices. State the objective, requirements, tests and limitations.
- Keep the deterministic investigation independent of optional AI.
- Respect phase gates. Obtain owner approval before moving to the next phase.

## Engineering

- Use typed contracts, explicit schemas, cohesive modules and versioned migrations.
- Add tests alongside behaviour. Execute relevant checks and report actual results and skipped checks.
- Preserve errors and represent missing data honestly. Never fabricate metrics or claim unverified behaviour.
- Keep documentation, README and project status current.
- Record approved material decisions in ADRs. Commit meaningful changes and push verified milestones without force-pushing.
- Keep credentials, local secrets and temporary artifacts out of commits.

## Boundaries

- Preserve the original documentation pack.
- Follow the approved experiment scope. Independent security review is required before experiment execution.
- Keep AI disabled by default and outside privileged operations.
- Do not claim Phase 1 complete until its acceptance gate has been verified and the owner approves transition.
