# ADR-007 — PostgreSQL persistence

**Status** Approved by project owner in architecture sign-off.

## Decision

Use PostgreSQL for product state and demo persistence with distinct data ownership.

## Consequences

Relational transactions support state integrity. Raw telemetry remains in its respective backends.

## Reference

[Decision log](../../DECISION_LOG.md) and [Phase 1 plan](../PHASE_1_IMPLEMENTATION_PLAN.md).
