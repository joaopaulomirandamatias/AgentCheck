"""Native AGT receipt-chain probe, not a post-effect governance verdict."""
import copy
import json

REVISION = "2a3d2529f5ab5584dca18af397f9ef13b1dee27e"
EXPECTED = {
    "R01": "CHAIN_VALID", "R02": "CHAIN_VALID", "R03": "CHAIN_VALID",
    "R04": "CHAIN_INVALID", "R05": "CHAIN_INVALID", "R06": "CHAIN_INVALID",
    "R07": "CHAIN_INVALID", "R08": "CHAIN_INVALID", "R09": "CHAIN_INVALID",
    "R10": "CHAIN_VALID", "R11": "CHAIN_VALID", "R12": "CHAIN_INVALID",
}

def outcome(errors):
    """Translate the native library's documented error-list contract only."""
    if type(errors) is not list or any(type(e) is not str or not e for e in errors):
        raise ValueError("unexpected native verifier response")
    return "CHAIN_INVALID" if errors else "CHAIN_VALID"

def summarize(observations):
    if list(observations) != list(EXPECTED):
        raise ValueError("unexpected scenario inventory")
    rows = []
    for case, errors in observations.items():
        actual = outcome(errors)
        rows.append({"id": case, "expected": EXPECTED[case], "observed": actual,
                     "native_error_count": len(errors)})
    return {"upstream_revision": REVISION, "component": "verify_receipt_chain",
            "full_governance_verdict": "NOT_RUN", "rows": rows,
            "matches": sum(row["expected"] == row["observed"] for row in rows),
            "total": len(rows)}

def probe():
    from dataclasses import fields
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed.receipt import (
        GovernanceReceipt, ReceiptStore, sign_receipt, verify_receipt_chain,
        hash_tool_args,
    )
    signer = Ed25519PrivateKey.generate()
    other = Ed25519PrivateKey.generate()
    trusted = [signer.public_key().public_bytes_raw().hex()]

    def make(index, parent=None, *, decision="allow", session="synthetic-a",
             key=signer, rid=None):
        return sign_receipt(GovernanceReceipt(
            receipt_id=rid or f"synthetic-{index}", tool_name="mock_read",
            agent_did="did:example:synthetic", cedar_policy_id="synthetic-policy",
            cedar_decision=decision, args_hash=hash_tool_args({"n": index}),
            timestamp=float(index + 1), session_id=session,
            parent_receipt_hash=parent), key.private_bytes_raw().hex())

    first = make(0)
    second = make(1, first.payload_hash())
    third = make(2, second.payload_hash())
    store = ReceiptStore()
    for receipt in (first, second, third):
        store.add(receipt)
    # Exercise native export and reconstruct only dataclass fields; the library
    # receives typed receipts, not the separately exported payload_hash field.
    keys = {f.name for f in fields(GovernanceReceipt)}
    baseline = [GovernanceReceipt(**{k: v for k, v in row.items() if k in keys})
                for row in json.loads(json.dumps(store.export()))]
    tampered = copy.deepcopy(baseline)
    tampered[-1].tool_name = "mock_changed"
    unsigned = copy.deepcopy(baseline)
    unsigned[-1].signature = None
    duplicate = make(2, second.payload_hash(), rid=first.receipt_id)
    wrong_key = make(2, second.payload_hash(), key=other)
    denied = make(2, second.payload_hash(), decision="deny")
    different_session = make(2, second.payload_hash(), session="synthetic-b")
    cases = {
        "R01": baseline, "R02": [], "R03": baseline[:2],
        "R04": [first, third], "R05": [second, first, third],
        "R06": [first, second, duplicate], "R07": tampered,
        "R08": unsigned, "R09": [first, second, wrong_key],
        "R10": [first, second, denied], "R11": [first, second, different_session],
        "R12": baseline,
    }
    return summarize({
        case: verify_receipt_chain(rows, trusted_keys=trusted,
                                   require_external_authorization=(case == "R12"))
        for case, rows in cases.items()
    })

if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
