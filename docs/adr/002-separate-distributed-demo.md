# ADR-002 — Separate distributed demo

**Status** Approved by project owner in architecture sign-off.

## Decision

Run the gateway, order, inventory and payment simulator as separate demo services with PostgreSQL persistence.

## Consequences

Provides a realistic request path while keeping the demo distinct from the control plane.

## Reference

[Decision log](../../DECISION_LOG.md) and [Phase 1 plan](../PHASE_1_IMPLEMENTATION_PLAN.md).
