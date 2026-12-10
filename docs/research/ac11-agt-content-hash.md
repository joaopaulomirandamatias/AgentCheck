# AC-11: stock AGT content-hash helper, pre-tool component probe

Status: implemented harness; native execution not yet observed. This is a separate 12-case synthetic component characterization, not the frozen 24 post-effect replay cases or full competitor parity. No changes to historical observations, runtime, schemas, or required dependencies.

## Pinned inputs and boundary

- Microsoft AGT source revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e: [stock helper](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/policy-engine/policy/lib/content_hash.rego), [official tests](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/policy-engine/policy/lib/content_hash_test.rego). MIT headers; no source vendored or redistributed.
- [OPA 1.23.1 release](https://github.com/open-policy-agent/opa/releases/tag/v1.23.1), Linux amd64 static binary, SHA-256 28e00fd0db09f55ebed607fbb8b94071ade8a01b98827a8133657b576220e237 from release asset listing, verified before execution. No claims of independent attestation or transitive security review.
- Direct local OPA query data.agt.content_hash.deny_if_mismatch; no custom Rego, no AGT SDK or full dispatcher execution. The helper is preventive and compares supplied strings rather than recomputing a digest. Undefined is NO_VERDICT, not ALLOW/PASS. No post-effect evidence integrity or provenance claim.

## Predeclared expectations

| ID | Declared | Observed | Expected helper outcome |
|---|---|---|---|
| H01 | valid digest A | A | NO_VERDICT |
| H02 | A | different valid digest B | DENY |
| H03 | A | absent | DENY |
| H04 | A | integer | DENY |
| H05 | absent | A | NO_VERDICT |
| H06 | absent | absent | NO_VERDICT |
| H07 | integer | A | NO_VERDICT |
| H08 | empty string | empty string | NO_VERDICT |
| H09 | malformed string | identical malformed string | NO_VERDICT |
| H10 | malformed string | different malformed string | DENY |
| H11 | A | null | DENY |
| H12 | null | A | NO_VERDICT |

These expectations follow the stock helper's string-presence and comparison semantics before execution; 5 DENY and 7 NO_VERDICT are predicted, not observed. A mismatch is reported as a failed experiment, never fixed by changing expectations after execution. Invalid response shape, duplicate JSON members, subprocess error and timeout are harness failures, not NO_VERDICT.

## Acceptance

Exact upstream commit and OPA version/digest checked; upstream six tests actually run; all 12 component probes compared with frozen expectations; archive setup seconds, input hashes, native version, official test log, harness LOC and observed rows. Six harness test methods distinguish undefined, deny, errors and malformed outputs. No models, real targets, secrets, cloud infrastructure or custom classifier. Read-only workflow permissions, fixed query and bounded evaluation timeout. The runner is not a hostile-code sandbox; setup uses public downloads. Review is internal. Native execution evidence is pending; G2 remains open. Full host/dispatcher behavior and parity require separate experiments.
