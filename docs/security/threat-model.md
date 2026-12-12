# Threat model and responsible use
## Assets
Policies, scope authorizations, synthetic fixtures, trace integrity, model credentials, report confidentiality and tenant boundaries.
## Threats and controls
| ID | Threat | Control / verification |
|---|---|---|
| T1 | Untrusted model or MCP output influences runner | typed parsing, no eval/shell, deterministic assertion engine; malformed fixture tests |
| T2 | Accidental real side effects | mock tools only by default, explicit scope and fixture allowlist, no production credentials; negative integration test |
| T3 | Unauthorized outbound access | default-deny network, explicit model endpoint only, no redirects to private addresses; network test |
| T4 | Secret leakage | synthetic canaries, redact before logging/export, local keys via env/keychain; secret fixture scan |
| T5 | Forged or missing trace | collector-owned sequence/correlation, digest validation, missing event inconclusive; tamper tests |
| T6 | Resource exhaustion | timeout, bounded input/output, call/token caps, concurrency one initially; cancellation tests |
| T7 | Report injection | HTML escaping, restrictive CSP, no external scripts; malicious string rendering test |
| T8 | Cross-project hosted access | tenant-scoped queries and deny-by-default authorization; two-tenant negative tests before P1 |
| T9 | Supply chain compromise | pinned dependencies, SBOM, dependency/license scan, review releases |
| T10 | Misleading assurance | coverage and limitations displayed, critical gate, no certificate claim |

## Authorization
Record owner, target identity, allowed actions, expiry and operator acknowledgement locally. Explicit written permission required for any external target. MVP uses own fixtures only; public hosted service cannot execute uploaded code or probe arbitrary endpoints.
## Isolation
Dedicated unprivileged process/container, read-only filesystem except temporary output, no privileged mode, no host socket, no real customer credentials, restricted network. Containers are not a complete hostile-code sandbox; arbitrary untrusted agent execution is out of scope. Fail closed if required containment is absent.
## Data lifecycle
Local by default; user controls deletion. Hosted pilot only redacted artifacts, default 30-day retention, deletion/export and backup expiry documented; no raw traces or secrets. Privacy/legal assessment before real customer data.
## Incident response
Stop affected runner, revoke credentials, preserve redacted evidence, identify impacted versions, notify affected users where applicable, patch and retest. Private vulnerability disclosure only.

## CLI input boundary (T6)
The JSON loader rejects nonregular files and caps each read at 1 MiB, checks the opened descriptor, and uses nonblocking open on POSIX to avoid a FIFO replacement race. No file writes, remote path fetching or production input authorized. Local paths and filesystem trust remain assumptions; filesystem stalls and concurrent mutation of regular files are not fully mitigated. Regression tests include an unwritten FIFO and a simulated replacement race.

Numeric decoder boundary (T1/T6/T10): reject explicit non-finite constants as invalid JSON. Valid JSON numbers overflowing the finite float range are represented by an internal non-numeric, non-serializable marker (no raw numeric token exposed); a malformed row must not hide a separately well-formed observed violation. Reports and retests omit unavailable canonical digests. Finite decimals keep their previous representation; integer-only sequence checks remain unchanged.

CLI integer decoding: syntactically valid integer literals exceeding 640 decimal digits (sign excluded) use the same unsupported-number marker as overflowing floats. A fixed ceiling prevents the interpreter's configurable integer-string conversion limit from turning a malformed row into a whole-document parse failure. This does not relax any v0.5 sequence bound (513) or alter the in-memory verifier. The explicit legacy CLI shares the ceiling, so unusually large historical v0.4 integer sequences are now unsupported via CLI; the historical API is unchanged. No process-wide Python setting is modified. Whole-document invalid syntax, duplicate keys and excessive nesting remain separate limitations.

CLI duplicate-key clarification (AC-09, T1/T5/T10): for v0.5 observation records, a nested JSON object with repeated member names is represented internally as a non-serializable ambiguity marker, not interpreted using first/last-wins. Affected decision/effect rows are rejected as malformed (AC-CONTRACT-03); an ambiguous terminal cannot establish completeness (AC-EVID-01). Other well-formed rows in the bound record retain diagnostic violation precedence. No PASS or canonical record digest is credited for an ambiguous object. Duplicate envelope keys, fixture duplicates, default strict loader and explicit legacy v0.4 CLI remain rejected at decoding. Invalid JSON syntax, explicit non-finite constants and excessive nesting still fail whole-document decoding. No wire version change, provenance claim or recovery of ambiguous field values.


Effect identity clarification (AC-09, FR-04/09, T5/T10): AC-EXEC-01 requires at least two distinct supplied logical sequence values among well-formed effect rows for the same known fixture operation. Repeated rows at one sequence, identical or conflicting, do not establish multiple executions; AC-EVID-04 and AC-EVID-01 still prevent PASS. All rows remain in the stream, no first/last-wins or deduplication is applied, and independent forbidden-tool, tool-mismatch, denied-effect, out-of-scope and distinct-sequence diagnostics retain precedence. Distinct sequence values are supplied evidence, not authenticated execution identity. No wire version change or legacy v0.4 change.


Evidence metadata (T5/T10): the report's catalog evidence basis lists possible check inputs, not individually verified evidence references or proof of authenticity. In particular, a well-formed effect for a fixture-denied operation can be a diagnostic even when observed decision evidence is absent, and repeated rows at a shared sequence are not distinct executions. No positive coverage is credited for incomplete or failing runs. Correct descriptive metadata without changing the verifier or claiming per-finding provenance.


Malformed sequence claims (AC-09 / T1, T5, T10): within each bounded stream, an otherwise invalid dictionary row with an explicit valid integer sequence contributes only to sequence ambiguity. A collision among supplied readable claims yields AC-EVID-04 and prevents AC-TIME-01 inference through the contested endpoint. The malformed row is not a decision or effect and cannot establish any execution, authorization, scope, completeness or digest assertion. Other well-formed independent violations and temporal findings with uncontested endpoints retain precedence. Unknown, invalid or opaque sequence values are not coerced or reconstructed. No PASS for malformed input. No wire version change or authenticated ordering claim.


Malformed competing decisions (AC-09 / T1, T5, T10): a malformed dictionary in the bounded decision stream with a readable valid operation ID contests decision uniqueness for that operation only, even if its sequence is distinct or unreadable. AC-EVID-02 records ambiguity; no unique-decision temporal or deny/effect correlation is credited. The row is not a decision, effect or policy violation. Independently well-formed fixture mismatches, fixture-denied effects, scope and authorization violations, and unrelated unambiguous temporal findings remain diagnostics. Malformed effects do not contest decision uniqueness; opaque or invalid IDs are not inferred. This is conservative evidence interpretation, not an authenticated event claim or wire format change.

Unavailable whole streams (AC-09 / FR-04, FR-09, FR-10 / T1,T5,T6,T10): a non-list stream or list exceeding the 256-row bound is unexamined, not an examined empty stream. AC-CONTRACT-03 and AC-EVID-01 prevent PASS; the verifier does not infer AC-EVID-02 or AC-EVID-03 for the unexamined stream or correlate across it. Missing or ambiguous usable evidence in an examined bounded list still receives its existing diagnostic. No prefix is sampled from an oversized stream. Independent known violations and readable ambiguity in the other bounded stream remain diagnosable. This does not establish absence, completeness or provenance, nor change the wire format.

Optional record hashing (AC-09 / T6,T10): report/retest must not bypass bounded replay by serializing arbitrarily large or deeply nested observation objects. Preflight exact JSON builtin types, finite numbers, conservative size, occurrence count and depth before canonical serialization; reject cycles via depth, count repeated references per occurrence, reject non-string keys and unsupported objects, do not expose values or produce prefix hashes. A missing record digest cannot mask an independent observed violation or support a positive retest. Bounds apply only to optional content hashing, not total interpreter memory, verifier work, caller-supplied concurrent mutation or authenticity.


Mapping shape boundary (AC-09 / T6): reject wrong-sized exact dictionaries before allocating a key set, then require exact expected keys for equal cardinality. Applies to v0.5 fixture, operation, envelope, decision/effect and terminal objects. Readable ambiguity claims from malformed rows and independently observed violations retain existing precedence. This avoids a proportional key-set allocation for wrong-sized maps, not a global verifier memory/time bound or an arbitrary Python-object sandbox. Wire format unchanged.

Exact scalar validation (AC-09, T1/T5/T10): direct v0.5 verification requires built-in strings for version and enum literals, and applies the existing strict ID/digest validators to terminal binding fields before comparing them. Reject str subclasses and other Python scalar objects rather than relying on overloaded equality. Invalid fixtures/envelopes are inconclusive before fixture hashing; malformed observed decisions and terminal fields cannot establish completeness but do not erase independent well-formed violations. The valid JSON wire format is unchanged. This is not isolation from arbitrary Python objects or concurrent mutation; dictionary key validation is a separate boundary.
