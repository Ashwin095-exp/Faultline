# 12 — Engineering Workflow and Coding-Agent Rules

## 1. Role of the coding agent

The coding agent is an implementation assistant, not the product owner or security approver. It must follow the project documentation and ask before making material architecture changes.

## 2. Mandatory rules

1. Read all relevant project documents before starting a phase.
2. Inspect the existing repository before modifying it.
3. Do not assume files, commands, dependencies or services exist.
4. Do not rewrite working modules without a clear reason.
5. Do not silently change the agreed stack.
6. Do not add infrastructure or dependencies without explaining why.
7. Do not invent API fields, database tables or product behaviour.
8. Do not hardcode fake metrics or claim tests passed without running them.
9. Do not expose secrets in code, logs, screenshots or commits.
10. Do not disable tests or weaken validation to make CI green.
11. Do not use broad exception handling that hides errors.
12. Do not swallow errors or return success-shaped fallback data.
13. Do not add arbitrary shell execution or unrestricted fault injection.
14. Do not let the LLM modify incident state or invoke privileged operations.
15. Preserve backward compatibility unless a reviewed migration says otherwise.

## 3. Before implementation

The agent must:
- State the phase and exact scope.
- Identify relevant requirements and acceptance criteria.
- Inspect repository structure and current status.
- Identify affected modules and interfaces.
- Propose a small implementation plan.
- List risks and tests.
- Ask for approval if a decision changes architecture, data model, security boundary or scope.

## 4. During implementation

- Work in small, reviewable changes.
- Keep functions and modules cohesive.
- Use type hints and explicit schemas.
- Validate at trust boundaries.
- Use parameterized queries.
- Keep secrets out of source control.
- Add tests alongside behaviour.
- Update docs when contracts change.
- Preserve useful error context without leaking sensitive data.
- Prefer deterministic code for core analysis.
- Avoid premature abstraction.

## 5. After implementation

The agent must report:
- Summary of changes.
- Exact files changed.
- Commands executed.
- Tests actually run and results.
- Tests not run and why.
- Security impact.
- Performance considerations.
- Known limitations.
- Acceptance criteria status.
- Any deviations from specification.

## 6. Definition of done for each task

A task is not done until:
- Requirements are met.
- Code is formatted and linted.
- Type checks pass where configured.
- Relevant tests pass.
- Failure paths are handled.
- Security implications are reviewed.
- Documentation is updated.
- No placeholder or fake data remains unless explicitly labelled as a fixture.
- The change can be explained by the project owner.

## 7. Change control

Create an Architecture Decision Record for material changes to:
- Frameworks or infrastructure.
- Data ownership or storage.
- Authentication and authorization.
- Telemetry pipeline.
- Experiment execution.
- AI provider or model boundary.
- API compatibility.
- Deployment topology.

The agent must not silently change an ADR. It should propose the change and wait for approval.

## 8. Git workflow

- Use descriptive branches and commits.
- Keep commits focused.
- Never commit secrets, local databases, telemetry dumps or generated credentials.
- Use `.gitignore`.
- Review diffs before committing.
- Do not force-push or rewrite shared history without explicit approval.
- Keep migration files in version control.
- Use pull-request checks as merge gates.

## 9. OpenCode first prompt

Paste this prompt into OpenCode after the documentation pack is in the repository:

> You are working on Faultline. Before writing code, read every Markdown file in the project documentation directory. Inspect the repository structure, Git status, existing configuration and available runtime tools. Do not modify or create application code.
>
> Produce a Phase 0 review report containing: (1) your understanding of the product, (2) contradictions or ambiguous requirements, (3) architecture risks, (4) security gaps, (5) missing data/API decisions, (6) frontend UX questions, (7) local environment constraints, (8) a proposed repository structure, and (9) a checklist of decisions that require owner approval.
>
> Do not invent facts about the repository. Separate observed facts from assumptions and recommendations. Do not mark any acceptance criterion as passed unless you have verified it. Do not start Phase 1. Wait for approval.

## 10. Human review responsibilities

The project owner must review:
- Architecture and data model changes.
- Security boundaries and experiment safety.
- Authentication/authorization implementation.
- External provider data handling.
- Evaluation methodology and published metrics.
- Deployment and release decisions.
- Final UI quality and product claims.
