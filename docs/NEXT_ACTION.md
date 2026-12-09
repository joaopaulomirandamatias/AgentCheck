# Next action — checkpoint 15
Resume from latest open stacked PR, currently #9 feat/ac10-mcp-v05 -> #8 feat/ac09-contract-v05 -> #1 docs/foundation-v1 -> main. Read live PR heads and coordination lease, not a stale SHA.
1. Verify checkpoint-only CI on #9; fix failures.
2. AC-12 #5: versioned OWASP ACS 0.1.6 mapping of all catalog IDs, distinguish local controls from partial relationships and enumerate unmapped mandatory requirements, trace/inspect/provenance/crypto/audit gaps. Separate Microsoft contract. Add machine-readable mapping and consistency tests. No conformance claim.
3. Then local JSON/HTML reports and explicit per-control coverage; implement reviewed FR-08 subset, escaping untrusted content and not declaring untested controls PASS.
4. AGT remains blocked; investigate reviewed pinned source build separately, do not downgrade or disable tests.
5. Independent G0/G1 review, G2 native-only/independent validation, customer evidence and owner license/merge decisions remain gates.
