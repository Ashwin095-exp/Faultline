# 05 — Domain Model and API Contracts

## 1. Domain entities

This is the initial conceptual model. Exact schema and migrations are Phase 0/implementation work.

### Workspace
- `id`
- `name`
- `created_at`
- `updated_at`
- `status`

### User
- `id`
- identity provider subject or local identity reference
- `email` (only if required)
- `created_at`
- `status`

### WorkspaceMembership
- `workspace_id`
- `user_id`
- `role`
- `created_at`

Roles should begin simple: `owner`, `admin`, `engineer`, `viewer`. Server-side authorization is mandatory.

### Service
- `id`
- `workspace_id`
- `service_name`
- `environment`
- `first_seen_at`
- `last_seen_at`
- `identity_attributes` (allowlisted, bounded)

### Incident
- `id`
- `workspace_id`
- `title`
- `status`
- `severity`
- `started_at`
- `ended_at`
- `detected_at`
- `environment`
- `summary`
- `evidence_coverage`
- `created_at`
- `updated_at`

### IncidentService
- `incident_id`
- `service_id`
- `impact_role` (suspected, affected, upstream, downstream)
- `evidence_reference`

### Evidence
- `id`
- `incident_id`
- `evidence_type` (trace, metric, log, deployment, experiment, rule)
- `source`
- `observed_at`
- `time_range_start`
- `time_range_end`
- `service_id` where known
- `trace_id` / `span_id` where applicable
- `query_reference`
- `summary`
- `integrity_metadata`

Avoid storing unrestricted raw log content in product tables. Apply redaction and retention policy.

### CandidateCause
- `id`
- `incident_id`
- `rank`
- `candidate_type`
- `candidate_reference`
- `score`
- `score_method_version`
- `uncertainty_label`
- `supporting_evidence_ids`
- `contradicting_evidence_ids`
- `created_at`

The `score` is a ranking score unless calibration is demonstrated. Do not display it as a probability by default.

### Experiment
- `id`
- `workspace_id`
- `scenario_id`
- `target_id`
- `status`
- `requested_by`
- `started_at`
- `ended_at`
- `parameters_redacted`
- `stop_reason`
- `result_reference`

### EvaluationRun
- `id`
- `workspace_id`
- `suite_version`
- `algorithm_version`
- `started_at`
- `completed_at`
- `status`
- `metrics_json`
- `artifact_reference`

### AuditEvent
- `id`
- `workspace_id`
- `actor_id`
- `action`
- `resource_type`
- `resource_id`
- `timestamp`
- `request_id`
- `outcome`
- `metadata_redacted`

## 2. Data integrity requirements

- Use stable UUIDs or another consistent opaque identifier.
- Store timestamps in UTC; render local time in the UI with timezone context.
- Use database constraints for valid states and relationships.
- Use foreign keys for relational integrity.
- Use transactions for multi-record state transitions.
- Use idempotency keys for retryable state-changing operations where needed.
- Define retention and deletion behaviour for telemetry references and audit records.
- Never trust workspace IDs supplied by the client without authorization checks.
- Do not accept arbitrary JSON blobs without schema and size limits.

## 3. API conventions

- Prefix APIs with `/api/v1`.
- Use JSON for standard request/response bodies.
- Use a consistent error envelope with stable machine-readable error codes.
- Validate request bodies, query parameters and path identifiers.
- Enforce pagination and maximum time ranges.
- Use UTC ISO 8601 timestamps.
- Use explicit API schemas generated from the backend where practical.
- Document APIs with OpenAPI.
- Do not expose internal stack traces, secrets, SQL details or provider responses to clients.

Example error shape:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The requested time range is invalid.",
    "request_id": "opaque-request-id",
    "details": []
  }
}
```

## 4. Initial API surface

These are conceptual endpoints; finalize exact paths and payloads in Phase 0.

### Health
- `GET /health/live`
- `GET /health/ready`

### Workspace
- `GET /api/v1/workspaces`
- `GET /api/v1/workspaces/{workspace_id}`

### Services and topology
- `GET /api/v1/workspaces/{workspace_id}/services`
- `GET /api/v1/workspaces/{workspace_id}/topology?from=&to=`

### Incidents
- `GET /api/v1/workspaces/{workspace_id}/incidents`
- `POST /api/v1/workspaces/{workspace_id}/incidents`
- `GET /api/v1/incidents/{incident_id}`
- `PATCH /api/v1/incidents/{incident_id}`
- `GET /api/v1/incidents/{incident_id}/timeline`
- `GET /api/v1/incidents/{incident_id}/evidence`
- `GET /api/v1/incidents/{incident_id}/candidates`

### Experiments
- `GET /api/v1/scenarios`
- `POST /api/v1/experiments`
- `GET /api/v1/experiments/{experiment_id}`
- `POST /api/v1/experiments/{experiment_id}/stop`

### Evaluation
- `GET /api/v1/evaluation/suites`
- `POST /api/v1/evaluation/runs`
- `GET /api/v1/evaluation/runs/{run_id}`

## 5. API security rules

- Authentication and authorization on every protected endpoint.
- Object-level authorization for incident, experiment and workspace IDs.
- Server-side allowlist validation for experiment target and scenario.
- Rate limits for expensive queries and experiment creation.
- Request body size limits.
- Strict CORS allowlist.
- CSRF protection for cookie-authenticated state-changing requests.
- Avoid putting credentials in URLs.
- Use idempotency for retried experiment start requests.
- Return safe errors and a request ID.
- Audit privileged actions.
