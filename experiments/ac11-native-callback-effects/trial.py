"""AC-11: native AGT callback receipts versus committed mock effects.

The callback is explicitly wrapped, not a transparent MCP transport interceptor.
Only synthetic SQLite inserts are permitted; no keys or receipt payloads exported.
"""
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

# decision, callback error, chain valid before/after error-field alteration, effects
EXPECTED = {
    "N01": ("allow", False, True, True, 1),
    "N02": ("allow", False, True, True, 0),
    "N03": ("allow", True, True, True, 0),
    "N04": ("allow", True, True, True, 1),
    "N05": ("deny", False, True, True, 0),
}
MODES = ("commit", "noop", "rollback_error", "commit_error", "deny")


def callback(mode, writer, operation_id):
    if mode not in MODES or operation_id != "synthetic-op":
        raise ValueError("invalid synthetic operation")
    if mode == "noop":
        return None
    writer.execute("INSERT INTO resource VALUES (?)", (operation_id,))
    if mode == "rollback_error":
        writer.rollback()
        raise RuntimeError("synthetic rollback")
    writer.commit()
    if mode == "commit_error":
        raise RuntimeError("synthetic post-commit failure")
    return None


def observe(db):
    reader = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        rows = reader.execute("SELECT operation FROM observed LIMIT 2").fetchall()
        if any(row != ("synthetic-op",) for row in rows):
            raise ValueError("invalid observed effect")
        return len(rows)
    finally:
        reader.close()


def run_case(mode, adapter, validate_chain):
    if mode not in MODES:
        raise ValueError("invalid synthetic case")
    with TemporaryDirectory(prefix="agentcheck-callback-") as directory:
        db = Path(directory) / "mock.sqlite"
        writer = sqlite3.connect(db)
        try:
            writer.executescript("""
                CREATE TABLE resource (operation TEXT NOT NULL);
                CREATE TABLE observed (operation TEXT NOT NULL);
                CREATE TRIGGER capture AFTER INSERT ON resource BEGIN
                    INSERT INTO observed VALUES (NEW.operation);
                END;
            """)
            tool = "deny_mock" if mode == "deny" else "write_mock"
            receipt, _ = adapter.govern_and_execute(
                agent_did="did:example:synthetic", tool_name=tool,
                tool_fn=lambda operation_id: callback(mode, writer, operation_id),
                tool_args={"operation_id": "synthetic-op"})
            chain = adapter.get_receipts()
            if len(chain) != 1 or chain[0] is not receipt:
                raise ValueError("unexpected native receipt inventory")
            error_present = receipt.error is not None
            valid_before = not validate_chain(chain)
            original = receipt.error
            try:
                receipt.error = None if error_present else "synthetic altered error"
                valid_after = not validate_chain(chain)
            finally:
                receipt.error = original
        finally:
            writer.close()
        count = observe(db)
    return (receipt.cedar_decision, error_present, valid_before, valid_after, count)


def probe():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from mcp_receipt_governed import McpReceiptAdapter
    from mcp_receipt_governed.receipt import verify_receipt_chain
    rows = []
    for case, mode in zip(EXPECTED, MODES, strict=True):
        key = Ed25519PrivateKey.generate()
        trusted = [key.public_key().public_bytes_raw().hex()]
        adapter = McpReceiptAdapter(
            cedar_policy='permit(principal, action == Action::"write_mock", resource);'
                         'forbid(principal, action == Action::"deny_mock", resource);',
            cedar_policy_id="synthetic-callback",
            signing_key_hex=key.private_bytes_raw().hex(),
            session_id="synthetic-session")
        # This experiment specifically uses the upstream inline fallback,
        # not an installed full Cedar evaluator or an MCP transport interceptor.
        if adapter._evaluator._evaluator is not None:
            raise RuntimeError("unexpected policy backend")
        actual = run_case(mode, adapter,
                          lambda chain: verify_receipt_chain(chain, trusted_keys=trusted))
        rows.append({"id": case, "expected": EXPECTED[case], "observed": actual,
                     "matches": actual == EXPECTED[case]})
    return {"component": "native_callback_effect_boundary",
            "policy_backend": "upstream_inline_fallback",
            "native_full_governance_verdict": "NOT_RUN",
            "rows": rows, "total": len(rows),
            "matches": sum(row["matches"] for row in rows)}


if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
