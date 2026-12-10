"""AC-11: compare stock receipt CLI with library on synthetic exports."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REVISION = "2a3d2529f5ab5584dca18af397f9ef13b1dee27e"
# CLI and library expectations differ by design; neither is a governance verdict.
EXPECTED = {
    "C01": (0, "CHAIN_VALID"),  # intact
    "C02": (0, "CHAIN_VALID"),  # empty
    "C03": (0, "CHAIN_VALID"),  # prefix
    "C04": (1, "CHAIN_INVALID"),  # middle omitted
    "C05": (0, "CHAIN_INVALID"),  # duplicate ID, valid links/signatures
    "C06": (0, "CHAIN_INVALID"),  # different signer, library trust list
    "C07": (1, "CHAIN_VALID"),  # incorrect exported payload_hash
    "C08": (0, "CHAIN_VALID"),  # absent exported payload_hash
    "C09": (1, "CHAIN_INVALID"),  # missing signature
    "C10": (1, "CHAIN_INVALID"),  # external authorization required
}


def unique_object(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def parse_cli(stdout, returncode, count):
    # Upstream emits text diagnostics even with --json. The final JSON
    # starts on its own line. Never infer a verdict from text or exit alone.
    starts = [i for i, line in enumerate(stdout.splitlines()) if line == "{"]
    if len(starts) != 1 or type(returncode) is not int or returncode not in (0, 1):
        raise ValueError("CLI execution or framing error")
    report = json.loads("\n".join(stdout.splitlines()[starts[0]:]),
                        object_pairs_hook=unique_object)
    if (type(report) is not dict or type(report.get("exit_code")) is not int
            or report["exit_code"] != returncode
            or report.get("passed") is not (returncode == 0)
            or type(report.get("total_receipts")) is not int
            or report["total_receipts"] != count
            or type(report.get("receipts")) is not list
            or len(report["receipts"]) != count):
        raise ValueError("inconsistent CLI result")
    failures = 0
    for i, row in enumerate(report["receipts"]):
        if (type(row) is not dict or type(row.get("index")) is not int
                or row["index"] != i or type(row.get("errors")) is not list
                or any(type(e) is not str or not e for e in row["errors"])
                or row.get("passed") is not (not row["errors"])):
            raise ValueError("inconsistent CLI receipt result")
        failures += len(row["errors"])
    if bool(failures) != bool(returncode):
        raise ValueError("CLI aggregate disagrees with receipts")
    return failures


def summarize(observed):
    if list(observed) != list(EXPECTED):
        raise ValueError("unexpected case inventory")
    rows = []
    for case, (code, cli_errors, library_errors) in observed.items():
        if (type(code) is not int or code not in (0, 1)
                or type(cli_errors) is not int or cli_errors < 0
                or bool(code) != bool(cli_errors)
                or type(library_errors) is not list
                or any(type(e) is not str or not e for e in library_errors)):
            raise ValueError("invalid native observation")
        library = "CHAIN_INVALID" if library_errors else "CHAIN_VALID"
        expected_code, expected_library = EXPECTED[case]
        rows.append({"id": case, "expected_cli_exit": expected_code,
                     "observed_cli_exit": code, "cli_error_count": cli_errors,
                     "expected_library": expected_library, "observed_library": library,
                     "library_error_count": len(library_errors),
                     "matches": (code, library) == (expected_code, expected_library)})
    return {"upstream_revision": REVISION, "component": "receipt_cli_vs_library",
            "full_governance_verdict": "NOT_RUN", "rows": rows,
            "total": len(rows), "matches": sum(r["matches"] for r in rows)}


def probe(script):
    from dataclasses import fields
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed.receipt import (
        GovernanceReceipt, ReceiptStore, sign_receipt, verify_receipt_chain, hash_tool_args,
    )
    signer = Ed25519PrivateKey.generate()
    other = Ed25519PrivateKey.generate()
    trusted = [signer.public_key().public_bytes_raw().hex()]

    def make(index, parent=None, key=signer, rid=None):
        return sign_receipt(GovernanceReceipt(
            receipt_id=rid or f"synthetic-{index}", tool_name="mock_read",
            agent_did="did:example:synthetic", cedar_policy_id="synthetic-policy",
            cedar_decision="allow", args_hash=hash_tool_args({"n": index}),
            timestamp=float(index + 1), session_id="synthetic",
            parent_receipt_hash=parent), key.private_bytes_raw().hex())

    first = make(0)
    second = make(1, first.payload_hash())
    third = make(2, second.payload_hash())
    store = ReceiptStore()
    for receipt in (first, second, third):
        store.add(receipt)
    baseline = store.export()
    wrong_hash = copy.deepcopy(baseline)
    wrong_hash[-1]["payload_hash"] = "0" * 64
    absent_hash = copy.deepcopy(baseline)
    del absent_hash[-1]["payload_hash"]
    unsigned = copy.deepcopy(baseline)
    unsigned[-1]["signature"] = None
    duplicate = make(2, second.payload_hash(), rid=first.receipt_id)
    wrong_signer = make(2, second.payload_hash(), key=other)
    cases = {
        "C01": baseline, "C02": [], "C03": baseline[:2],
        "C04": [baseline[0], baseline[2]],
        "C05": baseline[:2] + [duplicate.to_dict()],
        "C06": baseline[:2] + [wrong_signer.to_dict()],
        "C07": wrong_hash, "C08": absent_hash, "C09": unsigned, "C10": baseline,
    }
    keys = {f.name for f in fields(GovernanceReceipt)}
    observed = {}
    with tempfile.TemporaryDirectory(prefix="agt-receipt-cli-") as tmp:
        for case, rows in cases.items():
            path = Path(tmp) / f"{case}.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            command = [sys.executable, str(script), str(path), "--json"]
            required = case == "C10"
            if required:
                command.append("--require-external-authorization")
            result = subprocess.run(command, capture_output=True, text=True,
                                    timeout=15, check=False)
            errors = parse_cli(result.stdout, result.returncode, len(rows))
            reconstructed = [GovernanceReceipt(**{k: v for k, v in row.items() if k in keys})
                             for row in rows]
            library_errors = verify_receipt_chain(reconstructed, trusted_keys=trusted,
                                                  require_external_authorization=required)
            observed[case] = (result.returncode, errors, library_errors)
    return summarize(observed)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: trial.py PATH_TO_PINNED_VERIFY_RECEIPTS_PY")
    report = probe(Path(sys.argv[1]).resolve(strict=True))
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
