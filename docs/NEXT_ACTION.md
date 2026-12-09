# Next action — checkpoint 16
Resume from latest open stacked branch feat/ac12-acs-mapping -> PR #9 feat/ac10-mcp-v05 -> #8 -> #1 -> main. Discover the live PR number and head. Read the coordination lease before writes.
1. Verify AC-12 exact-revision CI and fix any failure. Internal consistency tests are not independent standards review. No conformance claims.
2. Implement reviewed FR-08 subset: local JSON/HTML reports and per-control outcomes with explicit coverage. Do not infer a PASS from absence of a finding; unexercised or unevidenced controls must remain NOT_EVALUATED/INCONCLUSIVE. Escape all untrusted content; no external scripts/network. Add tests and isolated PR.
3. Continue bounded mock runner, approval/argument binding, regression/retest contract, and competitor native-only validation in eligible order. AGT source build investigation remains separate; do not silently downgrade or disable failed checks.
4. Independent reviews, customer evidence, license and merge/release authorizations remain outstanding.
