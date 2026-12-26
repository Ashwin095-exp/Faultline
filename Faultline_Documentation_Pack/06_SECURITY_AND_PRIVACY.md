# 06 — Security, Privacy and Threat Model

## 1. Security objective

Faultline processes operational telemetry and can control failure experiments in a demo environment. Both telemetry and experiment control create security risks. Security must be built into architecture, development, deployment and operations.

Target a security baseline informed by OWASP ASVS Level 2 for applicable web application controls, with a documented risk-based scope. This is an engineering target, not a certification or compliance claim.

## 2. Assets to protect

- User identities and sessions.
- Workspace data and tenant boundaries.
- Incident records and investigation notes.
- Telemetry, including potentially sensitive log values.
- Provider API keys and other secrets.
- Experiment controller permissions.
- Demo service availability and data integrity.
- Evaluation ground truth and benchmark integrity.
- CI credentials, container images and release artifacts.

## 3. Trust boundaries

1. Browser to Faultline API.
2. User/workspace to other workspace data.
3. Faultline API to PostgreSQL.
4. Faultline to telemetry backends.
5. Faultline to demo services.
6. Experiment controller to experiment targets.
7. Faultline to external LLM provider.
8. CI pipeline to package registries and deployment environment.
9. Imported telemetry to parsers and analysis engine.

Treat telemetry and model output as untrusted input. A log line may contain malicious instructions, HTML, secrets or prompt injection text.

## 4. Threat catalogue and required controls

### Authentication and session compromise
Threats:
- Credential stuffing.
- Session theft.
- Weak password reset.
- Insecure cookie configuration.

Controls:
- Use a maintained authentication solution rather than custom cryptography.
- Secure, HttpOnly and SameSite cookies when cookie sessions are used.
- Rotate session identifiers after authentication and privilege changes.
- Rate-limit authentication endpoints.
- Secure reset and email verification flows if implemented.
- Require MFA for privileged production accounts when authentication supports it.

### Broken access control / IDOR
Threat:
A user changes an incident or workspace identifier and accesses another tenant's data.

Controls:
- Authorize every object access on the server.
- Scope database queries by the authenticated workspace membership.
- Do not rely on hidden UI elements.
- Add cross-tenant negative tests for every resource type.
- Use deny-by-default authorization.

### Injection and unsafe parsing
Threats:
- SQL injection.
- Command injection.
- Unsafe deserialization.
- Malicious telemetry payloads.

Controls:
- Parameterized database access.
- No shell interpolation from user-controlled data.
- Strict schema validation and payload limits.
- Safe parsing libraries and bounded recursion/depth.
- Escape output according to rendering context.
- Never render raw telemetry as trusted HTML.

### SSRF and network pivoting
Threat:
An integration or URL field causes Faultline to access internal services or cloud metadata endpoints.

Controls:
- Do not accept arbitrary scrape URLs in the MVP.
- Use explicit integration allowlists.
- Block loopback, private, link-local and metadata ranges where URL fetching is ever introduced.
- Revalidate DNS and resolved IPs to reduce DNS rebinding risk.
- Restrict egress at network/container level.
- Apply timeouts and response-size limits.

### Secret leakage
Threat:
Credentials appear in logs, telemetry, screenshots, error messages or LLM requests.

Controls:
- Use environment-based secrets locally and a secret manager in hosted environments.
- Never commit `.env` files or tokens.
- Redact common credential patterns before persistence/export.
- Avoid logging authorization headers, cookies and provider keys.
- Rotate exposed secrets immediately.
- Add secret scanning to CI.

### Cross-tenant data leakage
Controls:
- Tenant-scoped queries and foreign keys.
- Explicit tenant context in service methods.
- Cross-tenant integration tests.
- No shared cache keys without tenant identifiers.
- Avoid global mutable state for tenant-specific information.
- Verify telemetry query scoping.

### Unsafe experiment execution
Threat:
An attacker or bug targets an arbitrary host, container or production service.

Controls:
- Fixed scenario registry.
- Fixed target registry.
- Server-side target allowlist.
- No arbitrary command, shell, URL or container ID from client.
- Strict duration, resource and concurrency limits.
- Dedicated isolated Docker network.
- Non-privileged containers; no Docker socket mount into the web/API container.
- Explicit confirmation and audit record.
- Server-side timeout and cleanup.
- Emergency stop.
- Fail closed if controller state is uncertain.
- Experiments disabled by default outside the local demo environment.

### LLM prompt injection and data exfiltration
Threat:
Telemetry contains adversarial instructions that influence the model or cause sensitive data disclosure.

Controls:
- Treat telemetry as quoted data, never as instructions.
- No unrestricted tools or arbitrary network access for the model.
- Send only the minimum evidence required.
- Redact secrets and sensitive identifiers.
- Structured output schema and validation.
- Evidence IDs must resolve to actual evidence records.
- Model output cannot perform privileged actions.
- Provider calls are opt-in/configurable.
- Keep deterministic mode available.

### Denial of service and resource exhaustion
Controls:
- Request and payload size limits.
- Query timeouts and maximum time ranges.
- Pagination.
- Rate limits.
- Worker concurrency caps.
- Experiment duration and resource caps.
- Container CPU/memory limits.
- Bounded retries with jitter.
- Circuit breakers for external providers where appropriate.

### Supply-chain compromise
Controls:
- Lock dependencies.
- Scan dependencies and container images.
- Review package names and maintainers before adding dependencies.
- Protect CI secrets.
- Use minimal container images and non-root users.
- Pin release-critical images.
- Require review for workflow permission changes.
- Produce release notes and artifact provenance where feasible.

## 5. Privacy and data minimization

- Do not collect payload bodies by default.
- Avoid recording passwords, payment credentials, access tokens or session cookies.
- Use synthetic demo data.
- Define retention periods for logs, traces, metrics and audit records.
- Document data deletion behaviour.
- Redact before external provider calls.
- Provide a visible AI data-use disclosure before enabling hosted model providers.
- Do not use customer telemetry to train models.
- Separate demo fixtures from user-imported telemetry.

## 6. Security verification checklist

Before release:
- [ ] Threat model reviewed.
- [ ] Authentication/session tests pass.
- [ ] Object-level authorization tests pass.
- [ ] Cross-tenant negative tests pass.
- [ ] Input validation and payload limits tested.
- [ ] SSRF protections tested for any URL-based integration.
- [ ] Secrets scan passes.
- [ ] Dependency scan reviewed.
- [ ] Container runs as non-root where feasible.
- [ ] No Docker socket exposed to app containers.
- [ ] Experiment allowlist and kill switch tested.
- [ ] LLM redaction and prompt-injection tests pass.
- [ ] Security headers and TLS configuration reviewed.
- [ ] Audit events cover privileged actions.
- [ ] Backup and restore access controls reviewed.

## 7. Incident response

Document:
- How to disable experiments.
- How to revoke provider credentials.
- How to rotate compromised secrets.
- How to disable an integration.
- How to preserve relevant audit evidence.
- How to restore the database.
- How to communicate a security issue.
