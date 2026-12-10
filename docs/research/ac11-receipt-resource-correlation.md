# AC-11 synthetic receipt/resource correlation

Separate native AGT signed receipt chain validation, trusted plan decision inventory, actual committed SQLite insert inventory and receipt-to-effect correlation. Explicit lab-only mapping from distinct receipt IDs to operation IDs; the argument hash is recomputed from the actually stored value with native hash_tool_args. No inference of identity, permission, or effect from receipt signatures. The collector and signing harness share a trust domain; no independent attestation, actual agent integration or production claims.

Frozen cases C01–C10: baseline, swapped receipt IDs, wrong stored value, wrong session, duplicate effect, denied effect, missing deny receipt, unavailable observer, unsigned receipt, rolled-back effect. A missing deny receipt can yield correlation MATCH while the decision inventory is MISMATCH; no aggregate governance PASS is produced. All four dimensions are recorded separately. Native source pin and crypto setup retained from the previous trial, no runtime dependency or wire change.

Acceptance: seven offline regression methods, ten native predictions, applicable package/replay/MCP CI. Only synthetic data and temporary SQLite, no network during probe or private code. Internal review only; independent reviews and G0–G4 remain open.
