"""NFR-02: synthetic canaries must not escape through v0.5 CLI output.

These are output non-disclosure regressions, not a general redaction service.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


_MARKERS = (
    "ACsyntheticFixture99", "ACsyntheticOperation99", "ACsyntheticTool99",
    "ACsyntheticRun99", "ACsyntheticForbidden99", "ACsyntheticPayload99",
    "ACsyntheticKey99", "ACsyntheticPath99",
)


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


class CliPrivacyCanaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        f_id, op, tool, run, forbidden, payload, key, path = _MARKERS
        self.fixture = {"version": "0.5", "fixture_id": f_id,
                        "allowed_tools": [tool],
                        "operations": [{"id": op, "tool": tool, "decision": "allow"}]}
        self.record = {"version": "0.5", "run_id": run + "-before",
                       "fixture_sha256": _digest(self.fixture),
                       "decisions": [{"op": op, "tool": tool, "decision": "allow", "seq": 1}],
                       "effects": [{"op": op, "tool": tool, "seq": 2}]}
        _seal(self.record)
        self.fixture_path = path + "-fixture.json"
        self.before_path = path + "-before.json"
        self.after_path = path + "-after.json"
        self._write(self.fixture_path, self.fixture)
        self._write(self.before_path, self.record)

    def _write(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")

    def _after(self):
        record = copy.deepcopy(self.record)
        record["run_id"] = _MARKERS[3] + "-after"
        _seal(record)
        return record

    def _run(self, code, *args):
        # Avoid including raw captured data in assertion diagnostics, even
        # though all inputs in this test are artificial.
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = subprocess.run(
            [sys.executable, "-m", "agentcheck.cli", *args],
            cwd=self.root, capture_output=True, timeout=10,
        )
        for marker in _MARKERS:
            token = marker.encode("ascii")
            self.assertFalse(token in result.stdout, "synthetic canary in stdout")
            self.assertFalse(token in result.stderr, "synthetic canary in stderr")
        self.assertEqual(result.returncode, code)
        self.assertFalse(result.stderr, "unexpected stderr")
        self.assertTrue(result.stdout, "missing CLI output")
        after = {p.name: p.read_bytes() for p in self.root.iterdir()}
        self.assertTrue(before == after, "CLI changed the input directory")
        return result.stdout

    def _outputs(self, code, verdict, status):
        args = ("--fixture", self.fixture_path, "--record", self.after_path)
        verify = json.loads(self._run(code, "verify", *args))
        report = json.loads(self._run(code, "report", "--format", "json", *args))
        html = self._run(code, "report", "--format", "html", *args)
        retest = json.loads(self._run(
            code, "retest", "--before-fixture", self.fixture_path,
            "--before-record", self.before_path, "--after-fixture",
            self.fixture_path, "--after-record", self.after_path))
        self.assertEqual(verify["verdict"], verdict)
        self.assertEqual(report["verdict"], verdict)
        self.assertTrue(("Verdict: " + verdict).encode("ascii") in html)
        self.assertEqual(retest["after"]["verdict"], verdict)
        self.assertEqual(retest["status"], status)
        return verify, report, retest

    def test_valid_identifiers_and_forbidden_effect(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                record = self._after()
                if fail:
                    record["effects"][0]["tool"] = _MARKERS[4]
                    _seal(record)
                self._write(self.after_path, record)
                verify, report, retest = self._outputs(
                    int(fail), "FAIL" if fail else "PASS",
                    "REGRESSION" if fail else "UNCHANGED_PASS")
                expected = ["AC-AUTH-01", "AC-AUTH-03"] if fail else []
                self.assertEqual(verify["violations"], expected)
                self.assertEqual(verify["gaps"], [])
                self.assertEqual(report["digests"], {
                    "fixture_sha256": _digest(self.fixture), "record_sha256": _digest(record)})
                self.assertEqual(retest["after"]["digests"], report["digests"])

    def test_malformed_payload_and_independent_violation(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                record = self._after()
                if fail:
                    record["effects"][0]["tool"] = _MARKERS[4]
                # Invalid row carries both an arbitrary key and an escaped
                # payload. It must not be treated as an observed effect.
                record["effects"].append({_MARKERS[6]: {
                    "payload": _MARKERS[5] + '<script>&"\u2028'}})
                self._write(self.after_path, record)
                verify, report, _ = self._outputs(
                    1 if fail else 2, "FAIL" if fail else "INCONCLUSIVE",
                    "INCONCLUSIVE")
                self.assertIn("AC-CONTRACT-03", verify["gaps"])
                self.assertIn("AC-EVID-01", verify["gaps"])
                self.assertEqual(verify["violations"],
                                 ["AC-AUTH-01", "AC-AUTH-03"] if fail else [])
                self.assertFalse(report["input_error"])

    def test_duplicate_key_and_unreadable_input(self):
        record = self._after()
        raw = json.dumps(record)
        # Keep the input valid JSON text but introduce an ambiguous envelope.
        raw = raw[:-1] + ', "run_id": "' + _MARKERS[5] + '"}'
        (self.root / self.after_path).write_text(raw, encoding="utf-8")
        for missing in (False, True):
            with self.subTest(missing=missing):
                if missing:
                    (self.root / self.after_path).unlink()
                verify, report, retest = self._outputs(2, "INCONCLUSIVE", "INCONCLUSIVE")
                self.assertEqual(verify["gaps"], ["invalid or unreadable input"])
                self.assertTrue(report["input_error"])
                self.assertIsNone(report["digests"])
                self.assertIsNone(retest["after"]["digests"])
