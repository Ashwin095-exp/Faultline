# 09 — Testing and Evaluation Strategy

## 1. Quality philosophy

Passing tests is necessary but not sufficient. Tests must verify behaviour, security boundaries, data integrity and recovery. Evaluation must measure the actual diagnosis engine against controlled ground truth.

Do not claim that a system will never break in production. Use layered testing, staged deployment, monitoring and recovery plans to reduce risk.

## 2. Test pyramid

### Unit tests
Test:
- Detection rules.
- Time-window logic.
- Candidate ranking.
- Evidence scoring.
- Graph construction.
- Schema validation.
- Redaction.
- Experiment parameter validation.
- State transitions.
- Metric calculations.

### Integration tests
Test:
- API to PostgreSQL.
- API to telemetry backends.
- Collector export.
- Cross-service trace propagation.
- Worker processing.
- Experiment controller to registered demo target.
- LLM adapter with mocked providers and schema-invalid responses.

### End-to-end tests
Test:
- First-run setup.
- Demo traffic.
- Incident creation.
- Incident investigation.
- Evidence inspection.
- Experiment start/stop/cleanup.
- Evaluation run and report.
- Permission denial and error states.

### Security tests
Test:
- Authentication and session handling.
- Object-level authorization.
- Cross-tenant access.
- Input validation.
- SSRF controls if applicable.
- Injection attempts.
- Rate limits.
- Secret redaction.
- Experiment allowlist enforcement.
- Prompt injection in telemetry.
- Unsafe model output.

### Resilience tests
Test:
- Database unavailable.
- Telemetry backend unavailable.
- Collector restart.
- Worker crash.
- Duplicate and delayed telemetry.
- Out-of-order events.
- Browser disconnect during experiment.
- LLM timeout and rate limit.
- Partial traces.
- Repeated stop requests.

## 3. Scenario ground truth

Each scenario must have a versioned expected outcome:
- Failure type.
- Injected service/target.
- Start/end time.
- Expected symptoms.
- Expected affected services.
- Root-cause identity.
- Evidence expected to exist.
- Known ambiguous observations.

Keep ground-truth labels inaccessible to the diagnosis algorithm until scoring. Avoid data leakage through scenario names, labels, fixture metadata or hidden fields in API responses.

## 4. Evaluation metrics

### Detection
- Detection latency: detected timestamp minus scenario start timestamp.
- Detection precision and recall across scenario runs.
- False-positive rate on normal traffic.
- Missed detection rate.
- Duplicate incident rate.

### Root-cause ranking
- Top-1 accuracy.
- Top-k accuracy (for a defined k).
- Mean reciprocal rank (MRR).
- Inconclusive rate.
- Incorrect confident diagnosis rate.

### Evidence quality
- Evidence coverage.
- Fraction of claims linked to valid evidence.
- Supporting/contradicting evidence correctness.
- Evidence freshness and completeness.

### Operational quality
- Experiment success rate.
- Cleanup success rate.
- Mean time to restore demo environment.
- API latency and error rate.
- Telemetry ingestion lag.

### Human workflow
If user studies are performed:
- Time to identify root cause.
- Number of evidence-source switches.
- User correction rate.
- User-rated explanation usefulness.
Do not invent user-study results.

## 5. Evaluation protocol

1. Freeze scenario definitions and dataset version.
2. Freeze algorithm version and configuration.
3. Run baseline normal traffic.
4. Execute scenarios with randomized run order where appropriate.
5. Preserve raw run metadata and telemetry references.
6. Run detection/investigation without exposing ground truth.
7. Score output against ground truth after completion.
8. Repeat runs to estimate variability.
9. Report failed, incomplete and inconclusive runs.
10. Publish the exact command/configuration needed to reproduce results.

## 6. CI quality gates

Required checks should include:
- Formatting.
- Linting.
- Static type checking.
- Unit tests.
- Integration tests where CI environment supports dependencies.
- Frontend build.
- API schema generation/consistency.
- Dependency vulnerability scan.
- Secret scan.
- Container build and scan.
- Migration validation.
- E2E smoke tests.

Use separate fast pull-request checks and slower scheduled/release checks. Never silently skip a failed check.

## 7. Test data and edge cases

At minimum cover:
- No telemetry.
- Sparse telemetry.
- Delayed telemetry.
- Duplicate telemetry.
- Out-of-order timestamps.
- Clock skew.
- Missing trace IDs.
- Partial traces.
- Unknown service names.
- Service rename/version changes.
- Very high event volume.
- Empty and very long log messages.
- Malformed payloads.
- Unicode and unusual characters.
- Conflicting evidence.
- Multiple simultaneous failures.
- Failure during cleanup.
- Duplicate API requests.
- User permission changes mid-session.
- Provider quota exhausted.
- Invalid or hallucinated evidence IDs from model output.

## 8. Release criteria

- All P0 automated checks pass.
- No known critical defect remains open.
- High-severity security findings are fixed or explicitly risk-accepted by the project owner.
- Database migrations and rollback/forward strategy are tested.
- Backup and restore are demonstrated.
- Evaluation output is reproducible.
- Known limitations are documented.
- A release candidate is exercised in a clean environment.
