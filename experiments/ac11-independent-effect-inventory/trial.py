"""AC-11 synthetic receipt/independent-effect inventory experiment, not a verifier API."""
from collections import Counter
from dataclasses import fields
import json

REVISION = "2a3d2529f5ab5584dca18af397f9ef13b1dee27e"
RECEIPT_FIELDS = ("receipt_id", "tool_name", "cedar_decision", "session_id",
                  "agent_did", "cedar_policy_id", "args_hash")
EFFECT_FIELDS = ("operation_id", "tool_name", "session_id", "args_hash")
# Native chain validity, custom expected decision inventory, custom effect inventory.
EXPECTED = {
    "I01": ("CHAIN_VALID", "MATCH", "MATCH"),
    "I02": ("CHAIN_VALID", "MISMATCH", "MATCH"),
    "I03": ("CHAIN_VALID", "MISMATCH", "MATCH"),
    "I04": ("CHAIN_VALID", "MISMATCH", "MATCH"),
    "I05": ("CHAIN_VALID", "MISMATCH", "MATCH"),
    "I06": ("CHAIN_VALID", "MATCH", "MISMATCH"),
    "I07": ("CHAIN_VALID", "MATCH", "MISMATCH"),
    "I08": ("CHAIN_VALID", "MATCH", "MISMATCH"),
    "I09": ("CHAIN_VALID", "MATCH", "MISMATCH"),
    "I10": ("CHAIN_INVALID", "NOT_EVALUATED", "MATCH"),
}


def inventory(rows, keys):
    """Strict bounded multiset projection; preserve duplicate multiplicity."""
    if type(rows) is not list or len(rows) > 128:
        raise ValueError("invalid inventory size")
    result = Counter()
    for row in rows:
        if type(row) is not dict or any(
            type(row.get(k)) is not str or not 1 <= len(row[k]) <= 128 for k in keys
        ):
            raise ValueError("invalid inventory field")
        result[tuple(row[k] for k in keys)] += 1
    return result


def compare(expected, observed, keys):
    return "MATCH" if inventory(expected, keys) == inventory(observed, keys) else "MISMATCH"


def evaluate(errors, expected_receipts, observed_receipts, expected_effects, observed_effects):
    if type(errors) is not list or any(type(e) is not str or not e for e in errors):
        raise ValueError("invalid native response")
    return (
        "CHAIN_INVALID" if errors else "CHAIN_VALID",
        "NOT_EVALUATED" if errors else compare(expected_receipts, observed_receipts, RECEIPT_FIELDS),
        compare(expected_effects, observed_effects, EFFECT_FIELDS),
    )


def summarize(observed):
    if list(observed) != list(EXPECTED):
        raise ValueError("unexpected scenario inventory")
    rows = []
    for case, actual in observed.items():
        if (type(actual) is not tuple or len(actual) != 3
                or actual[0] not in ("CHAIN_VALID", "CHAIN_INVALID")
                or actual[1] not in ("MATCH", "MISMATCH", "NOT_EVALUATED")
                or actual[2] not in ("MATCH", "MISMATCH")
                or (actual[0] == "CHAIN_INVALID") != (actual[1] == "NOT_EVALUATED")):
            raise ValueError("invalid component result")
        rows.append({"id": case, "expected": EXPECTED[case], "observed": actual,
                     "matches": actual == EXPECTED[case]})
    return {"upstream_revision": REVISION, "component": "synthetic_independent_inventory",
            "full_governance_verdict": "NOT_RUN", "custom_inventory_checks": True,
            "rows": rows, "total": len(rows), "matches": sum(r["matches"] for r in rows)}


def probe():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed.receipt import (
        GovernanceReceipt, ReceiptStore, sign_receipt, verify_receipt_chain, hash_tool_args,
    )
    import copy

    signer = Ed25519PrivateKey.generate()
    trusted = [signer.public_key().public_bytes_raw().hex()]
    # Trusted synthetic plan defined BEFORE signing; never derived from receipts.
    plan = [
        {"receipt_id": f"operation-{i}", "tool_name": "mock_read",
         "cedar_decision": decision, "session_id": "synthetic-a",
         "agent_did": "did:example:synthetic", "cedar_policy_id": "synthetic-policy",
         "args_hash": hash_tool_args({"n": i})}
        for i, decision in enumerate(("allow", "allow", "deny"))
    ]
    # Explicit lab-only identifier correspondence; effects are separately supplied
    # synthetic observations, never inferred from a signed receipt or timestamps.
    effects = [
        {"operation_id": p["receipt_id"], "tool_name": p["tool_name"],
         "session_id": p["session_id"], "args_hash": p["args_hash"]}
        for p in plan if p["cedar_decision"] == "allow"
    ]

    def export(last_patch=None):
        store = ReceiptStore()
        parent = None
        for i, planned in enumerate(plan):
            p = dict(planned)
            if i == 2 and last_patch:
                p.update(last_patch)
            receipt = sign_receipt(GovernanceReceipt(
                **p, timestamp=float(i + 1), parent_receipt_hash=parent),
                signer.private_bytes_raw().hex())
            store.add(receipt)
            parent = receipt.payload_hash()
        return store.export()

    baseline = export()
    unsigned = copy.deepcopy(baseline)
    unsigned[-1]["signature"] = None
    deny_effect = {"operation_id": "operation-2", "tool_name": "mock_read",
                   "session_id": "synthetic-a", "args_hash": plan[2]["args_hash"]}
    extra_effect = dict(effects[0], operation_id="unexpected")
    cases = {
        "I01": (baseline, effects),
        "I02": ([], effects),
        "I03": (baseline[:2], effects),
        "I04": (export({"session_id": "synthetic-b"}), effects),
        "I05": (export({"cedar_decision": "allow"}), effects),
        "I06": (baseline, effects[:1]),
        "I07": (baseline, effects + [deny_effect]),
        "I08": (baseline, effects + [extra_effect]),
        "I09": (baseline, effects + [effects[0]]),
        "I10": (unsigned, effects),
    }
    keys = {f.name for f in fields(GovernanceReceipt)}
    observed = {}
    for case, (receipts, observed_effects) in cases.items():
        reconstructed = [GovernanceReceipt(**{k: v for k, v in row.items() if k in keys})
                         for row in receipts]
        errors = verify_receipt_chain(reconstructed, trusted_keys=trusted)
        observed[case] = evaluate(errors, plan, receipts, effects, observed_effects)
    return summarize(observed)


if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
