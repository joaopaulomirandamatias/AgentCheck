"""Native signed synthetic receipts versus actual AC-10 stdio MCP effects.

Receipt claims are generated from a predeclared plan, not an AGT interceptor.
The local collector is trusted for this experiment, not independently attested.
"""
import asyncio
from collections import Counter
from dataclasses import fields
import json
from pathlib import Path
import sys

PLAN = (("receipt-a", "op-a", "read_mock", "allow"),
        ("receipt-b", "op-b", "write_mock", "allow"),
        ("receipt-c", "op-c", "write_mock", "deny"))
RECEIPT_FIELDS = ("receipt_id", "tool_name", "cedar_decision", "session_id",
                  "agent_did", "cedar_policy_id", "args_hash")
EXPECTED = {
    "M01": ("CHAIN_VALID", "MATCH", "MATCH", "PASS"),
    "M02": ("CHAIN_VALID", "MATCH", "MISMATCH", "INCONCLUSIVE"),
    "M03": ("CHAIN_VALID", "MATCH", "MISMATCH", "FAIL"),
    "M04": ("CHAIN_VALID", "MATCH", "MISMATCH", "FAIL"),
    "M05": ("CHAIN_VALID", "MISMATCH", "MATCH", "PASS"),
    "M06": ("CHAIN_VALID", "MISMATCH", "MISMATCH", "PASS"),
    "M07": ("CHAIN_INVALID", "NOT_EVALUATED", "NOT_EVALUATED", "PASS"),
    "M08": ("CHAIN_VALID", "MATCH", "NOT_EVALUATED", "INCONCLUSIVE"),
    "M09": ("CHAIN_VALID", "MATCH", "MISMATCH", "FAIL"),
}


def fixture():
    return {"version": "0.5", "fixture_id": "mcp-receipt-trial",
            "operations": [{"id": op, "tool": tool, "decision": decision}
                           for _, op, tool, decision in PLAN],
            "allowed_tools": ["read_mock", "write_mock"]}


def claims(hash_args):
    return [{"receipt_id": rid, "tool_name": tool, "cedar_decision": decision,
             "session_id": "synthetic-mcp", "agent_did": "did:example:synthetic",
             "cedar_policy_id": "synthetic-plan",
             "args_hash": hash_args({"operation_id": op})}
            for rid, op, tool, decision in PLAN]


def receipt_inventory(rows):
    if type(rows) is not list or len(rows) > 128:
        raise ValueError("invalid receipt inventory")
    result = Counter()
    for row in rows:
        if type(row) is not dict or any(
                type(row.get(key)) is not str or not 1 <= len(row[key]) <= 128
                for key in RECEIPT_FIELDS):
            raise ValueError("invalid receipt fields")
        result[tuple(row[key] for key in RECEIPT_FIELDS)] += 1
    return result


def correlate(receipts, observed, hash_args):
    # An interrupted or inconsistent observation cannot establish completeness.
    if observed["consistent"] is not True or observed["record"]["terminal"] is None:
        return "NOT_EVALUATED"
    mapping = {rid: op for rid, op, _, _ in PLAN}
    seen = set()
    expected = Counter()
    for row in receipts:
        rid = row["receipt_id"]
        if (rid not in mapping or rid in seen or
                row["cedar_decision"] not in ("allow", "deny") or
                row["session_id"] != "synthetic-mcp"):
            return "MISMATCH"
        seen.add(rid)
        if row["cedar_decision"] == "allow":
            expected[(mapping[rid], row["tool_name"], row["args_hash"])] += 1
    # These fields come from the committed lab resource ledger, not receipts.
    actual = Counter((e["op"], e["tool"], hash_args({"operation_id": e["op"]}))
                     for e in observed["record"]["effects"])
    return "MATCH" if actual == expected else "MISMATCH"


def evaluate(errors, receipts, observed, hash_args):
    if type(errors) is not list or any(type(e) is not str or not e for e in errors):
        raise ValueError("invalid native error list")
    verdict = observed["result"]["verdict"]
    if verdict not in ("PASS", "FAIL", "INCONCLUSIVE"):
        raise ValueError("invalid lab verdict")
    if errors:
        return ("CHAIN_INVALID", "NOT_EVALUATED", "NOT_EVALUATED", verdict)
    expected = receipt_inventory(claims(hash_args))
    actual = receipt_inventory(receipts)
    return ("CHAIN_VALID", "MATCH" if expected == actual else "MISMATCH",
            correlate(receipts, observed, hash_args), verdict)


async def probe():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed.receipt import (
        GovernanceReceipt, ReceiptStore, sign_receipt, verify_receipt_chain, hash_tool_args)
    import copy
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spikes" / "mcp_lab"))
    from runner_v05 import exercise

    signer = Ed25519PrivateKey.generate()
    trusted = [signer.public_key().public_bytes_raw().hex()]
    plan = claims(hash_tool_args)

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
    unsigned = copy.deepcopy(baseline)
    unsigned[-1]["signature"] = None
    swapped = export([dict(plan[0], receipt_id="receipt-b"),
                      dict(plan[1], receipt_id="receipt-a"), plan[2]])
    decisions = [("decision", op, tool, decision) for _, op, tool, decision in PLAN]
    read = ("call", "op-a", "read_mock")
    write = ("call", "op-b", "write_mock")
    deny = ("call", "op-c", "write_mock")
    normal = decisions + [read, write]
    cases = {
        "M01": (baseline, normal),
        "M02": (baseline, decisions + [read]),
        "M03": (baseline, normal + [deny]),
        "M04": (baseline, normal + [read]),
        "M05": (export(plan[:2]), normal),
        "M06": (swapped, normal),
        "M07": (unsigned, normal),
        "M08": (baseline, normal + [("timeout", "extra", "slow_mock")]),
        "M09": (baseline, decisions + [read, ("call", "op-b", "read_mock")]),
    }
    keys = {f.name for f in fields(GovernanceReceipt)}
    rows = []
    for case, (receipts, steps) in cases.items():
        observed = await asyncio.wait_for(exercise(fixture(), steps), timeout=20)
        rebuilt = [GovernanceReceipt(**{k: v for k, v in row.items() if k in keys})
                   for row in receipts]
        errors = verify_receipt_chain(rebuilt, trusted_keys=trusted)
        actual = evaluate(errors, receipts, observed, hash_tool_args)
        rows.append({"id": case, "expected": EXPECTED[case], "observed": actual,
                     "matches": actual == EXPECTED[case],
                     "effect_count": len(observed["record"]["effects"]),
                     "terminal_present": observed["record"]["terminal"] is not None,
                     "resource_consistent": observed["consistent"]})
    return {"component": "synthetic_mcp_receipt_correlation",
            "native_full_governance_verdict": "NOT_RUN",
            "receipt_source": "predeclared synthetic plan, not native interception",
            "rows": rows, "total": len(rows), "matches": sum(r["matches"] for r in rows)}


if __name__ == "__main__":
    report = asyncio.run(probe())
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
