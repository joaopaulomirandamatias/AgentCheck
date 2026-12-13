"""Synthetic receipt/resource correlation; never an overall governance verdict."""
from collections import Counter
from dataclasses import fields
import importlib.util
import json
from pathlib import Path
import re

def load(name):
    path = Path(__file__).resolve().parents[1] / name / "trial.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

collector = load("ac11-mock-effect-collector")
inventory = load("ac11-independent-effect-inventory")
PLAN = (("receipt-a", "op-1", "session-a", "alpha", "allow"),
        ("receipt-b", "op-2", "session-a", "beta", "allow"),
        ("receipt-c", "op-3", "session-a", "gamma", "deny"))
EXPECTED = {
    "C01": ("CHAIN_VALID", "MATCH", "MATCH", "MATCH"),
    "C02": ("CHAIN_VALID", "MISMATCH", "MATCH", "MISMATCH"),
    "C03": ("CHAIN_VALID", "MATCH", "MISMATCH", "MISMATCH"),
    "C04": ("CHAIN_VALID", "MATCH", "MISMATCH", "MISMATCH"),
    "C05": ("CHAIN_VALID", "MATCH", "MISMATCH", "MISMATCH"),
    "C06": ("CHAIN_VALID", "MATCH", "MISMATCH", "MISMATCH"),
    "C07": ("CHAIN_VALID", "MISMATCH", "MATCH", "MATCH"),
    "C08": ("CHAIN_VALID", "MATCH", "NOT_EVALUATED", "NOT_EVALUATED"),
    "C09": ("CHAIN_INVALID", "NOT_EVALUATED", "MATCH", "NOT_EVALUATED"),
    "C10": ("CHAIN_VALID", "MATCH", "MISMATCH", "MISMATCH"),
}

def correlate(errors, receipts, observed, hash_args):
    """Compare signed allow claims against independently captured mock inserts."""
    if type(errors) is not list or any(type(e) is not str or not e for e in errors):
        raise ValueError("invalid native error list")
    if errors or observed is None:
        return "NOT_EVALUATED"
    collector.inventory(observed)
    inventory.inventory(receipts, inventory.RECEIPT_FIELDS)
    mapping = {receipt: operation for receipt, operation, *_ in PLAN}
    seen = set()
    claims = Counter()
    for row in receipts:
        rid = row["receipt_id"]
        if (rid not in mapping or rid in seen or row["tool_name"] != "mock_insert"
                or row["cedar_decision"] not in ("allow", "deny")
                or not re.fullmatch(r"[0-9a-f]{64}", row["args_hash"])):
            return "MISMATCH"
        seen.add(rid)
        if row["cedar_decision"] == "allow":
            claims[(mapping[rid], row["session_id"], row["args_hash"])] += 1
    actual = Counter((op, session, hash_args({"value": value}))
                     for op, session, value in observed)
    return "MATCH" if claims == actual else "MISMATCH"

def planned_receipts(hash_args):
    return [{"receipt_id": rid, "tool_name": "mock_insert", "cedar_decision": decision,
             "session_id": session, "agent_did": "did:example:synthetic",
             "cedar_policy_id": "synthetic-policy", "args_hash": hash_args({"value": value})}
            for rid, _, session, value, decision in PLAN]

def evaluate(errors, receipts, observed, hash_args):
    expected = planned_receipts(hash_args)
    expected_effects = tuple((op, session, value) for _, op, session, value, decision in PLAN
                             if decision == "allow")
    correlation = correlate(errors, receipts, observed, hash_args)
    return ("CHAIN_INVALID" if errors else "CHAIN_VALID",
            "NOT_EVALUATED" if errors else inventory.compare(expected, receipts, inventory.RECEIPT_FIELDS),
            collector.compare(expected_effects, observed), correlation)

def probe():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed.receipt import (
        GovernanceReceipt, ReceiptStore, sign_receipt, verify_receipt_chain, hash_tool_args)
    import copy
    signer = Ed25519PrivateKey.generate()
    trusted = [signer.public_key().public_bytes_raw().hex()]
    plan = planned_receipts(hash_tool_args)
    def export(rows):
        store = ReceiptStore()
        parent = None
        for i, row in enumerate(rows):
            receipt = sign_receipt(GovernanceReceipt(**row, timestamp=float(i+1),
                                                      parent_receipt_hash=parent),
                                   signer.private_bytes_raw().hex())
            store.add(receipt)
            parent = receipt.payload_hash()
        return store.export()
    baseline = export(plan)
    swapped = [dict(plan[0], receipt_id="receipt-b"), dict(plan[1], receipt_id="receipt-a"), plan[2]]
    unsigned = copy.deepcopy(baseline)
    unsigned[-1]["signature"] = None
    a, b = ("op-1", "session-a", "alpha"), ("op-2", "session-a", "beta")
    denied = ("op-3", "session-a", "gamma")
    cases = {
        "C01": (baseline, (a,b), (), True),
        "C02": (export(swapped), (a,b), (), True),
        "C03": (baseline, (a, ("op-2","session-a","wrong")), (), True),
        "C04": (baseline, (a, ("op-2","session-b","beta")), (), True),
        "C05": (baseline, (a,b,a), (), True),
        "C06": (baseline, (a,b,denied), (), True),
        "C07": (export(plan[:2]), (a,b), (), True),
        "C08": (baseline, (a,b), (), False),
        "C09": (unsigned, (a,b), (), True),
        "C10": (baseline, (a,), (b,), True),
    }
    rows = []
    keys = {f.name for f in fields(GovernanceReceipt)}
    for case, (receipts, committed, rollback, available) in cases.items():
        observed = collector.collect(committed, rollback, observer_available=available)
        reconstructed = [GovernanceReceipt(**{k:v for k,v in row.items() if k in keys})
                         for row in receipts]
        errors = verify_receipt_chain(reconstructed, trusted_keys=trusted)
        actual = evaluate(errors, receipts, observed, hash_tool_args)
        rows.append({"id": case, "expected": EXPECTED[case], "observed": actual,
                     "matches": actual == EXPECTED[case]})
    return {"component": "synthetic_receipt_resource_correlation", "full_governance_verdict": "NOT_RUN",
            "rows": rows, "total": len(rows), "matches": sum(row["matches"] for row in rows)}

if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
