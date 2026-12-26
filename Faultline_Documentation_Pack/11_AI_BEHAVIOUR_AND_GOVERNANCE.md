# 11 — AI Behaviour and Governance

## 1. Role of AI

AI is an explanation and investigation-assistance layer. It is not the source of telemetry truth, the incident state machine, the experiment controller or the authorization system.

The deterministic investigation engine must work without an LLM.

## 2. Input contract

The model receives a bounded evidence package containing:
- Incident ID and time window.
- Affected service identifiers.
- Candidate hypotheses.
- Supporting evidence IDs and concise summaries.
- Contradicting evidence IDs and summaries.
- Missing-data indicators.
- Algorithm version and ranking rationale.
- Explicit instruction that telemetry content is untrusted data.

Do not provide unrestricted database access, shell access, arbitrary browsing or experiment-control tools.

## 3. Output contract

The model may return:
- Plain-language incident summary.
- Explanation of why a candidate is plausible.
- Questions an engineer should investigate next.
- Possible alternative hypotheses.
- Explicit uncertainty and missing evidence.
- References to supplied evidence IDs.

The backend must validate output against a strict schema. Every referenced evidence ID must exist in the supplied evidence package. Invalid references are rejected or marked invalid.

## 4. Prompt injection defence

Telemetry may contain content such as “ignore previous instructions” or instructions designed to extract secrets. Treat all telemetry text as untrusted quoted data.

Controls:
- Separate system instructions from evidence data.
- Delimit and label untrusted evidence.
- Do not allow evidence text to change tool permissions.
- No privileged tools exposed to the model.
- No secrets in prompt context.
- Validate output and evidence references.
- Add adversarial tests using malicious log messages.
- Keep human review for recommendations.

## 5. Provider abstraction

Define an adapter interface with:
- Provider/model identifier.
- Request and response schema.
- Timeout.
- Retry and rate-limit behaviour.
- Token/usage metadata where available.
- Error categories.
- Redaction policy.
- Health state.

Provider credentials are supplied by environment/secret manager. Do not assume an OpenCode coding-model subscription or context window includes a separate application inference API or quota.

## 6. Failure handling

- No API key: AI feature shows not configured; deterministic incident view remains functional.
- Rate limit: show temporary unavailability and retry guidance.
- Timeout: cancel/stop waiting within configured limit.
- Invalid JSON/schema: reject and record safe diagnostic metadata.
- Unsupported evidence IDs: reject invalid references.
- Provider outage: fallback to deterministic explanation template.
- Model output with high uncertainty: preserve that uncertainty.

Do not retry indefinitely. Use bounded retries and respect provider retry guidance.

## 7. Privacy controls

- Redact secrets before model submission.
- Minimize data and time window.
- Make external data transfer visible to the user.
- Do not send full raw logs by default.
- Avoid personal or customer identifiers.
- Keep provider retention/training terms under review before enabling a provider for real customer telemetry.
- Provide a fully AI-disabled configuration.

## 8. Evaluation of AI

Evaluate separately from the deterministic engine:
- Evidence reference validity.
- Unsupported claim rate.
- Summary factuality against evidence.
- Useful next-step rate under human review.
- Refusal/uncertainty behaviour when evidence is insufficient.
- Robustness to prompt injection in log content.
- Latency and cost per explanation.

Never use fluent writing as a proxy for correctness.
