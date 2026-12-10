"""Pinned AGT SDK stock default-policy dispatcher probe; no tool is executed."""
import argparse
import asyncio
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from importlib.metadata import version
from pathlib import Path

REV = "2a3d2529f5ab5584dca18af397f9ef13b1dee27e"
OPA_SHA256 = "28e00fd0db09f55ebed607fbb8b94071ade8a01b98827a8133657b576220e237"
QUERY = "data.agt.defaults.verdict"
MODULES = ("agt_default", "approval", "budgets", "confidence", "content_hash",
           "drift", "egress", "agt_ifc", "patterns", "redact")
A = "sha256:" + "a" * 64
B = "sha256:" + "b" * 64
MISSING = object()
HASH_DENY = "tool_content_hash_mismatch"
BUDGET_DENY = "budget_tool_calls_exceeded"


def cases():
    # Frozen predictions for stock policy composition, not replay labels.
    specs = [
        ("D01", A, A, True, 0, "allow", None),
        ("D02", A, B, True, 0, "deny", HASH_DENY),
        ("D03", A, MISSING, True, 0, "deny", HASH_DENY),
        ("D04", MISSING, A, True, 0, "allow", None),
        ("D05", MISSING, MISSING, True, 0, "allow", None),
        ("D06", A, B, False, 0, "allow", None),
        ("D07", A, A, True, 2, "deny", BUDGET_DENY),
        ("D08", A, B, True, 2, "deny", BUDGET_DENY),
        ("D09", A, B, True, 1, "deny", HASH_DENY),
        # Host validation of these malformed fields is exploratory, not scored.
        ("D10", "malformed", "malformed", True, 0, None, None),
        ("D11", A, 123, True, 0, None, None),
        ("D12", 123, A, True, 0, None, None),
        ("D13", A, None, True, 0, None, None),
    ]
    rows = []
    for cid, declared, observed, enforce, count, decision, reason in specs:
        tool = {"type": "Tool", "id": "synthetic_read"}
        call = {"name": "synthetic_read", "id": cid, "args": {}}
        if declared is not MISSING:
            tool["content_hash"] = declared
        if observed is not MISSING:
            call["content_hash"] = observed
        rows.append({
            "id": cid, "tool": tool,
            "snapshot": {"tool_call": call, "envelope": {"budgets": {
                "tool_call_count": count, "token_count": 0,
                "elapsed_seconds": 0, "cost_usd": 0}}},
            "config": {"content_hash": {"enforce": enforce},
                       "budgets": {"tool_call_count": 2}},
            "expected": None if decision is None else {"decision": decision, "reason": reason},
        })
    return rows


def manifest(case):
    return {
        "agent_control_specification_version": "0.4.0-alpha.1",
        "metadata": {"name": "agentcheck-synthetic-dispatcher"},
        "policies": {"stock": {"type": "rego", "bundle": "./policy", "query": QUERY}},
        "intervention_points": {"pre_tool_call": {
            "policy_target": "$.tool_call.args", "policy_target_kind": "tool_args",
            "tool_name_from": "$.tool_call.name", "policy": {"id": "stock"}}},
        "tools": {"synthetic_read": case["tool"]},
    }


def prepare(directory, lib, case):
    policy = directory / "policy"
    policy.mkdir()
    for name in MODULES:
        shutil.copyfile(lib / (name + ".rego"), policy / (name + ".rego"))
    (policy / "data.json").write_text(json.dumps({"agt": {"defaults": {
        "config": case["config"]}}}, allow_nan=False), encoding="utf-8")
    path = directory / "manifest.json"
    path.write_text(json.dumps(manifest(case), allow_nan=False), encoding="utf-8")
    return path


def classify(decision, reason):
    # Do not count an operational/runtime failure as a stock policy rejection.
    if type(decision) is not str or decision not in ("allow", "deny", "transform"):
        raise ValueError("unexpected native decision")
    if reason is not None and type(reason) is not str:
        raise ValueError("unexpected native reason")
    status = "native_policy_decision"
    if reason and reason.startswith(("runtime_error:", "host_error:")):
        status = "runtime_or_host_error"
    return {"status": status, "decision": decision, "reason": reason}


def record(case, observation):
    expected = case["expected"]
    match = None if expected is None else (
        observation["status"] == "native_policy_decision" and
        all(observation.get(key) == value for key, value in expected.items()))
    return {**case, "observed": observation, "match": match,
            "full_governance_verdict": "NOT_RUN"}


def diagnose_opa(opa, bundle, policy_input):
    """Run the exact OPA CLI query separately; never use its result as a SDK verdict."""
    source = "sdk_policy_input" if isinstance(policy_input, dict) else "empty_compile_probe"
    payload = policy_input if source == "sdk_policy_input" else {}
    command = [str(opa), "eval", "--format", "json", "--stdin-input",
               "--bundle", str(bundle.resolve(strict=True)), QUERY]
    try:
        completed = subprocess.run(
            command, input=json.dumps(payload, allow_nan=False), text=True,
            capture_output=True, timeout=10, check=False)
    except subprocess.TimeoutExpired:
        return {"input_source": source, "status": "timeout"}
    except OSError as exc:
        return {"input_source": source, "status": "spawn_error",
                "error_type": type(exc).__name__}
    # These outputs contain only pinned stock policy and authorized synthetic input.
    # Bound persisted diagnostics; direct OPA output is not a governance verdict.
    return {"input_source": source, "status": "completed",
            "exit_code": completed.returncode,
            "stdout": completed.stdout[:4096],
            "stderr": completed.stderr[:4096],
            "truncated": len(completed.stdout) > 4096 or len(completed.stderr) > 4096}


async def execute(lib, opa):
    # Only the actual pinned native SDK; no policy or annotator dispatcher override.
    from agent_control_specification import AgentControl, InterventionPoint, _native
    if version("agent-control-specification") != "0.4.0b0" or not _native.__file__:
        raise RuntimeError("unexpected native SDK version")
    rows = []
    for case in cases():
        with tempfile.TemporaryDirectory(prefix="ac11-agt-") as tmp:
            path = prepare(Path(tmp), lib, case)
            try:
                control = AgentControl.from_path(str(path))
            except Exception as exc:
                observation = {"status": "construction_error", "error_type": type(exc).__name__}
            else:
                try:
                    result = await control.evaluate_intervention_point(
                        InterventionPoint.PRE_TOOL_CALL, case["snapshot"])
                except Exception as exc:
                    observation = {"status": "evaluation_error", "error_type": type(exc).__name__}
                else:
                    observation = classify(result.verdict.decision.value, result.verdict.reason)
                    if observation["status"] == "runtime_or_host_error":
                        observation["opa_diagnostic"] = diagnose_opa(
                            opa, path.parent / "policy", result.policy_input)
            rows.append(record(case, observation))
    return rows


def summarize(rows):
    scored = [row for row in rows if row["match"] is not None]
    return {"upstream_revision": REV, "sdk_version": "0.4.0b0", "query": QUERY,
            "scope": "native_sdk_pre_tool_stock_default_policy",
            "cases": rows, "scored": len(scored),
            "matches": sum(row["match"] is True for row in scored),
            "exploratory": len(rows) - len(scored),
            "full_governance_verdicts": 0, "custom_policy_grader_loc": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lib", type=Path, required=True)
    parser.add_argument("--opa", type=Path, required=True)
    args = parser.parse_args()
    opa = args.opa.resolve(strict=True)
    if hashlib.sha256(opa.read_bytes()).hexdigest() != OPA_SHA256:
        raise ValueError("OPA digest mismatch")
    os.environ["ACS_OPA_PATH"] = str(opa)
    result = summarize(asyncio.run(execute(args.lib.resolve(strict=True), opa)))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0 if result["scored"] == result["matches"] == 9 else 1


if __name__ == "__main__":
    raise SystemExit(main())
