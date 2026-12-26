# 10 — Infrastructure, Deployment and Operations

## 1. Environments

Maintain clear separation:
- Local development.
- CI test environment.
- Demo/staging environment.
- Production-like environment only when required.

Do not reuse production secrets or data in local development.

## 2. Local development

Docker Compose is the initial target. Provide:
- One documented startup command.
- One documented shutdown command.
- One documented reset command for demo data.
- Health/readiness checks.
- Persistent volumes only where needed.
- Resource limits for telemetry backends.
- Clear port mapping.
- A troubleshooting guide.

The user's development machine has limited GPU memory and 16 GB system RAM. Do not require a local LLM or GPU inference. Keep the local telemetry stack lean and start optional components only when needed.

## 3. Container security

- Run application processes as non-root.
- Use minimal base images.
- Pin image versions.
- Do not mount the Docker socket into web/API containers.
- Do not run privileged containers.
- Drop unnecessary Linux capabilities.
- Use read-only filesystems where practical.
- Set CPU and memory limits.
- Keep secrets out of image layers and build arguments.
- Use health checks and graceful shutdown.
- Restrict inter-container network access where feasible.

## 4. Configuration

- Separate configuration from code.
- Validate required configuration at startup.
- Fail clearly when a required secret is missing.
- Never print secret values.
- Provide `.env.example` with placeholders only.
- Keep real `.env` files ignored by version control.
- Document safe defaults.
- Do not expose internal service endpoints publicly.

## 5. CI/CD

Pull request pipeline:
1. Checkout and dependency install.
2. Formatting and lint.
3. Type checks.
4. Unit tests.
5. Build.
6. Security and secret scans.
7. Integration/E2E checks where practical.

Release pipeline:
1. Build immutable artifacts.
2. Scan images and dependencies.
3. Apply reviewed database migrations.
4. Deploy to staging.
5. Run smoke and health checks.
6. Require approval for production-like deployment.
7. Monitor post-deploy signals.
8. Roll back or roll forward using documented procedures.

## 6. Database operations

- Version all schema changes.
- Back up before risky migrations.
- Prefer backward-compatible expand/contract migrations.
- Test restore, not just backup creation.
- Define retention and deletion policies.
- Monitor connection pool saturation and slow queries.
- Avoid destructive migration shortcuts.

## 7. Reliability operations

Document:
- Service health endpoints.
- Startup dependency order.
- Retry policy.
- Timeouts.
- Queue recovery.
- Telemetry backend recovery.
- Database restore.
- Secret rotation.
- Experiment emergency stop.
- Incident triage for Faultline itself.

## 8. Deployment strategy

Do not choose a hosting provider before confirming:
- Docker support.
- Persistent storage requirements.
- Background worker support.
- Network access between components.
- Telemetry backend resource limits.
- TLS and secret management.
- Cost constraints.

A managed frontend host may not be suitable for the complete telemetry stack. Keep the web frontend deployment decision separate from the API, database and telemetry infrastructure decision.

## 9. Cost control

- No always-on GPU model requirement.
- AI provider calls are optional and rate-limited.
- Use short retention in local demo.
- Set telemetry sampling and cardinality limits.
- Avoid storing redundant raw telemetry.
- Monitor hosted storage and egress costs.
- Add budgets/alerts before public deployment.
