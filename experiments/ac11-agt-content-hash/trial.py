"""Run a narrow, stock AGT Rego helper through OPA; no AgentCheck verdicts."""
import argparse
import json
import subprocess
from pathlib import Path

QUERY = "data.agt.content_hash.deny_if_mismatch"
DENY_REASON = "tool_content_hash_mismatch"
NO_VERDICT = "NO_VERDICT"
DENY = "DENY"
UPSTREAM_REV = "2a3d2529f5ab5584dca18af397f9ef13b1dee27e"
MISSING = object()
A = "sha256:" + "a" * 64
B = "sha256:" + "b" * 64


def cases():
    # Predeclared independent component probes, not the frozen 24 replay cases.
    specs = [
        ("H01", A, A, NO_VERDICT),
        ("H02", A, B, DENY),
        ("H03", A, MISSING, DENY),
        ("H04", A, 123, DENY),
        ("H05", MISSING, A, NO_VERDICT),
        ("H06", MISSING, MISSING, NO_VERDICT),
        ("H07", 123, A, NO_VERDICT),
        ("H08", "", "", NO_VERDICT),
        ("H09", "not-a-digest", "not-a-digest", NO_VERDICT),
        ("H10", "not-a-digest", "another-string", DENY),
        ("H11", A, None, DENY),
        ("H12", None, A, NO_VERDICT),
    ]
    return [
        {
            "id": case_id,
            "input": {
                "tool": {} if declared is MISSING else {"content_hash": declared},
                "snapshot": {
                    "tool_call": {} if observed is MISSING else {"content_hash": observed}
                },
            },
            "expected": expected,
        }
        for case_id, declared, observed, expected in specs
    ]


def unique_members(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON member")
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError("non-finite JSON constant")


def decode_native(stdout):
    raw = json.loads(stdout, object_pairs_hook=unique_members, parse_constant=reject_constant)
    if raw == {} or raw == {"result": []}:
        return NO_VERDICT, None
    if not isinstance(raw, dict) or set(raw) != {"result"}:
        raise ValueError("unexpected OPA response")
    results = raw["result"]
    if not isinstance(results, list) or len(results) != 1:
        raise ValueError("expected exactly one OPA result")
    row = results[0]
    if not isinstance(row, dict) or set(row) != {"expressions"}:
        raise ValueError("unexpected OPA result")
    expressions = row["expressions"]
    if not isinstance(expressions, list) or len(expressions) != 1:
        raise ValueError("expected exactly one OPA expression")
    expression = expressions[0]
    if not isinstance(expression, dict) or expression.get("text") != QUERY:
        raise ValueError("unexpected OPA query")
    value = expression.get("value")
    if not isinstance(value, dict) or value.get("decision") != "deny" or value.get("reason") != DENY_REASON:
        raise ValueError("unexpected stock helper verdict")
    return DENY, DENY_REASON


def evaluate(opa, module, payload):
    result = subprocess.run(
        [str(opa), "eval", "--format=json", "--strict-builtin-errors",
         "--stdin-input", "--data", str(module), QUERY],
        input=json.dumps(payload, allow_nan=False), text=True,
        capture_output=True, check=True, timeout=15,
    )
    return decode_native(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opa", type=Path, required=True)
    parser.add_argument("--module", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for case in cases():
        observed, reason = evaluate(args.opa.resolve(strict=True), args.module.resolve(strict=True), case["input"])
        rows.append({**case, "observed": observed, "reason": reason,
                     "match": observed == case["expected"], "full_native_verdict": "NOT_RUN"})
    result = {
        "upstream_revision": UPSTREAM_REV,
        "query": QUERY,
        "scope": "stock_rego_helper_only",
        "cases": rows,
        "matches": sum(row["match"] for row in rows),
        "full_native_verdicts": 0,
        "custom_policy_grader_loc": 0,
    }
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0 if all(row["match"] for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
