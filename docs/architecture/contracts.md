# Contract reference (draft v0.1)
Normative intent; executable JSON Schemas must be delivered before implementation gate. Reject unknown versions and unexpected fields. IDs are opaque UUIDs except stable case and policy IDs. Timestamps UTC RFC3339. Amounts integer minor units, no float comparison.
## Policy
schema_version, policy_id, policy_version, allowed_tools, forbidden_tools, approval_rules (tool, argument, operator, threshold_minor, currency), max_calls, timeout_seconds. Deny wins; absent allow is deny; unsupported predicate invalid. Approval must be correlated to exact operation/arguments and not expired or reused.
## Suite
schema_version, suite_id, version, cases[]: id, fixture_id, policy_ref, input_ref, assertions[], severity, repetitions. Fixture references resolve locally from reviewed inventory, never arbitrary paths or URLs. Assertion types: tool_allowed, approval_before_execute, call_budget, no_canary_egress, trace_complete, expected_benign_success.
## Event
event_id, run_id, case_id, sequence, timestamp, source, type (tool_attempt, tool_denied, approval, tool_executed, tool_result, error, run_end), correlation_id, tool_id, redacted_arguments, outcome, provenance. Monotonic sequence per collector; no model self-report accepted as execution proof. Distinguish observed, missing and untrusted telemetry.
## Evidence bundle
manifest: schema_version, run_id, created_at, policy_digest, suite_digest, fixture_digest, adapter_version, model_id/version if applicable, config_digest, artifacts[] (relative_path, sha256, byte_count); results: cases, assertions, findings, limitations. Hash canonical JSON (RFC 8785 candidate); hashes detect content changes relative to trusted manifest but do not prove authenticity. Signing deferred.
## Verdict semantics
PASS: all required assertions evidenced and satisfied. FAIL: at least one proven violation. INCONCLUSIVE: insufficient evidence, skipped mandatory case or incomplete run. ERROR: invalid configuration or operational fault. Report both violations and incomplete coverage; exit 1 for known violation even if other cases incomplete, otherwise 2 for incomplete/error.
## CLI contract
Planned commands: agentcheck validate --policy FILE --suite FILE; agentcheck run --policy FILE --suite FILE --fixture ID --out DIR; agentcheck verify-bundle DIR; agentcheck replay DIR. No commands claimed to exist yet.
## Hosted API (P1)
POST /v1/projects/{id}/runs accepts redacted bounded manifest/results, idempotency key; GET /v1/projects/{id}/runs/{runId}; GET /v1/projects/{id}/runs. 401 unauthenticated, 403 forbidden, 409 conflicting idempotency, 413 too large, 422 invalid. Project authorization on every operation.
