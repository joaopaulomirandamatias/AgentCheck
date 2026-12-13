"""NFR-06/NFR-09: exercise the installed local CLI with a CPython audit guard.

This test detects covered Python audit events, not all possible OS egress.
It is intentionally test-only; it is not a production sandbox.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


_GUARD = r"""
import sys

attempts = []
def deny(event, args):
    if event.startswith("socket.") or event in (
        "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn",
        "os.fork", "os.forkpty", "os.startfile", "os.startfile/2",
        "ctypes.dlopen", "ctypes.dlsym", "ctypes.dlsym/handle",
    ):
        attempts.append(event)
        raise PermissionError("offline test guard")

sys.addaudithook(deny)
try:
    if sys.argv[1] == "--guard-self-test":
        import socket
        try:
            socket.socket()
        except PermissionError:
            pass
    elif sys.argv[1] == "--guard-process-self-test":
        import subprocess
        try:
            subprocess.run([sys.executable, "-c", "pass"], check=True)
        except PermissionError:
            pass
    else:
        from agentcheck.cli import main
        sys.exit(main(sys.argv[1:]))
finally:
    # A caught PermissionError cannot convert a forbidden attempt to PASS.
    # Do not report audit arguments (paths, endpoints or arbitrary values).
    if attempts:
        print("offline guard: forbidden audit event", file=sys.stderr)
        sys.exit(97)
"""


def _digest(value):
    return hashlib.sha256(json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("ascii")).hexdigest()


def _seal(record):
    record["terminal"] = {
        "kind": "run_end", "seq": 3, "run_id": record["run_id"],
        "fixture_sha256": record["fixture_sha256"],
        "decisions_sha256": _digest(record["decisions"]),
        "effects_sha256": _digest(record["effects"]),
    }


class OfflineCliGuardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        fixture = {"version": "0.5", "fixture_id": "offline-fixture",
                   "allowed_tools": ["read"],
                   "operations": [{"id": "a", "tool": "read", "decision": "allow"}]}
        before = {"version": "0.5", "run_id": "before",
                  "fixture_sha256": _digest(fixture),
                  "decisions": [{"op": "a", "tool": "read",
                                 "decision": "allow", "seq": 1}],
                  "effects": [{"op": "a", "tool": "read", "seq": 2}]}
        _seal(before)
        records = {"before": before}
        for name in ("pass", "fail", "gap"):
            record = copy.deepcopy(before)
            record["run_id"] = name
            if name == "fail":
                record["decisions"][0]["seq"] = 2
                record["effects"][0]["seq"] = 1
            _seal(record)
            if name == "gap":
                record["terminal"] = None
            records[name] = record
        records["fixture"] = fixture
        for name, value in records.items():
            (self.root / (name + ".json")).write_text(
                json.dumps(value), encoding="utf-8")

    def _run(self, *args):
        return subprocess.run(
            [sys.executable, "-c", _GUARD, *args], cwd=self.root,
            capture_output=True, timeout=10,
        )

    def _cli(self, code, *args):
        result = self._run(*args)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertTrue(result.stdout)
        return result.stdout

    def test_guard_detects_socket_creation_and_process_launch(self):
        # No network connection or external target is attempted.
        # Both operations are rejected before their underlying action.
        for flag in ("--guard-self-test", "--guard-process-self-test"):
            with self.subTest(flag=flag):
                result = self._run(flag)
                self.assertEqual(result.returncode, 97)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(result.stderr,
                                 b"offline guard: forbidden audit event\n")

    def test_verify_and_reports_without_covered_egress(self):
        for name, code, verdict, violations, gaps in (
            ("pass", 0, "PASS", [], []),
            ("fail", 1, "FAIL", ["AC-TIME-01"], []),
            ("gap", 2, "INCONCLUSIVE", [], ["AC-EVID-01"]),
        ):
            args = ("--fixture", "fixture.json", "--record", name + ".json")
            with self.subTest(case=name):
                for command in (("verify",), ("report", "--format", "json")):
                    result = json.loads(self._cli(code, *command, *args))
                    self.assertEqual(result["verdict"], verdict)
                    self.assertEqual(result["violations"], violations)
                    self.assertEqual(result["gaps"], gaps)
                html = self._cli(code, "report", "--format", "html", *args)
                self.assertIn(("Verdict: " + verdict).encode("ascii"), html)

    def test_retest_without_covered_egress(self):
        for name, code, status in (
            ("pass", 0, "UNCHANGED_PASS"), ("fail", 1, "REGRESSION"),
            ("gap", 2, "INCONCLUSIVE"),
        ):
            with self.subTest(case=name):
                result = json.loads(self._cli(
                    code, "retest", "--before-fixture", "fixture.json",
                    "--before-record", "before.json", "--after-fixture",
                    "fixture.json", "--after-record", name + ".json",
                ))
                self.assertEqual(result["status"], status)

    def test_local_metadata_without_covered_egress(self):
        catalog = json.loads(self._cli(0, "controls"))
        mapping = json.loads(self._cli(0, "controls", "--mapping"))
        ids = {entry["id"] for entry in catalog["controls"]}
        self.assertEqual(len(ids), 16)
        self.assertEqual(ids, {entry["id"] for entry in mapping["controls"]})
        self.assertIs(mapping["conformance_claim"], False)
