"""NFR-04 measurement probe: 20 fixed synthetic offline v0.5 CLI cases.

Not a certification, reference laptop measurement, or resource-exhaustion test.
No user-provided fixtures, real targets, model requests, or runtime dependency.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

from agentcheck import __version__


SIZES = (1, 8, 32, 64, 128)
# Expected answers are fixed independently of the verifier.
EXPECTED = {
    "pass": (0, {"contract_version": "0.5", "verdict": "PASS", "violations": [], "gaps": []}),
    "late": (1, {"contract_version": "0.5", "verdict": "FAIL", "violations": ["AC-TIME-01"], "gaps": []}),
    "missing-terminal": (2, {"contract_version": "0.5", "verdict": "INCONCLUSIVE", "violations": [],
                            "gaps": ["AC-EVID-01"]}),
    "unbound": (2, {"contract_version": "0.5", "verdict": "INCONCLUSIVE", "violations": [],
                    "gaps": ["AC-EVID-05"]}),
}
TARGET_SECONDS = 60
CASE_TIMEOUT = 10


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":"), allow_nan=False)
                          .encode("ascii")).hexdigest()


def corpus():
    """Yield unique IDs and fresh fixtures/records; no verifier calls."""
    for size in SIZES:
        for variant in EXPECTED:
            case_id = f"n{size}-{variant}"
            operations = [{"id": f"op-{i}", "tool": "read", "decision": "allow"}
                          for i in range(size)]
            fixture = {"version": "0.5", "fixture_id": case_id,
                       "allowed_tools": ["read"], "operations": operations}
            record = {"version": "0.5", "run_id": "run-" + case_id,
                      "fixture_sha256": digest(fixture),
                      "decisions": [dict(op, seq=i + 1)
                                    for i, op in enumerate(
                                        {"op": row["id"], "tool": row["tool"],
                                         "decision": row["decision"]} for row in operations)],
                      "effects": [{"op": row["id"], "tool": row["tool"],
                                   "seq": size + i + 1}
                                  for i, row in enumerate(operations)]}
            if variant == "late":
                record["decisions"][0]["seq"], record["effects"][0]["seq"] = (
                    record["effects"][0]["seq"], record["decisions"][0]["seq"])
            record["terminal"] = {
                "kind": "run_end", "seq": 2 * size + 1, "run_id": record["run_id"],
                "fixture_sha256": record["fixture_sha256"],
                "decisions_sha256": digest(record["decisions"]),
                "effects_sha256": digest(record["effects"]),
            }
            if variant == "missing-terminal":
                record["terminal"] = None
            elif variant == "unbound":
                record["fixture_sha256"] = "0" * 64
            yield case_id, size, variant, fixture, record


def run_case(root, case_id, size, variant):
    expected_code, expected = EXPECTED[variant]
    start = time.perf_counter()
    status = "execution_error"
    try:
        result = subprocess.run(
            [sys.executable, "-m", "agentcheck.cli", "verify",
             "--fixture", case_id + "-fixture.json",
             "--record", case_id + "-record.json"],
            cwd=root, capture_output=True, timeout=CASE_TIMEOUT,
        )
        try:
            observed = json.loads(result.stdout)
        except (ValueError, RecursionError):
            observed = None
        if (not result.stderr and result.returncode == expected_code
                and observed == expected):
            status = "matched"
        elif observed is not None and not result.stderr and result.returncode in (0, 1, 2):
            status = "wrong_result"
    except (OSError, subprocess.TimeoutExpired):
        pass
    # Do not include arbitrary subprocess stdout, stderr, paths or environment.
    return {"case_id": case_id, "operations": size, "expected_verdict": expected["verdict"],
            "status": status, "elapsed_seconds": time.perf_counter() - start}


def measure():
    with tempfile.TemporaryDirectory(prefix="agentcheck-nfr04-") as directory:
        root = Path(directory)
        cases = list(corpus())
        for case_id, _, _, fixture, record in cases:
            for suffix, value in (("fixture", fixture), ("record", record)):
                (root / f"{case_id}-{suffix}.json").write_text(
                    json.dumps(value, ensure_ascii=True, allow_nan=False), encoding="ascii")
        # Include interpreter startup, reading and parsing, verification,
        # stdout capture, and result checks; exclude fixture preparation.
        start = time.perf_counter()
        results = []
        for case_id, size, variant, _, _ in cases:
            item = run_case(root, case_id, size, variant)
            results.append(item)
            if item["status"] == "execution_error":
                break
        elapsed = time.perf_counter() - start
    complete = len(results) == len(cases) and all(
        row["status"] != "execution_error" for row in results)
    correct = complete and all(row["status"] == "matched" for row in results)
    return {
        "measurement": "nfr04-synthetic-cli-v1", "agentcheck_version": __version__,
        "environment": {"system": platform.system(), "machine": platform.machine(),
                        "python": platform.python_version(),
                        "implementation": platform.python_implementation(),
                        "logical_cpu_count": os.cpu_count()},
        "planned_cases": len(cases), "executed_cases": len(results),
        "measurement_complete": complete, "all_expected": correct,
        "elapsed_seconds": elapsed, "target_seconds": TARGET_SECONDS,
        "within_target": elapsed < TARGET_SECONDS if correct else None,
        "cases": results,
    }


def exit_code(summary):
    if not summary["measurement_complete"]:
        return 2
    return 0 if summary["all_expected"] and summary["within_target"] else 1


if __name__ == "__main__":
    summary = measure()
    print(json.dumps(summary, sort_keys=True, allow_nan=False))
    sys.exit(exit_code(summary))
