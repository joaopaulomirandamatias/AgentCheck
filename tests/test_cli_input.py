"""Regression tests for bounded file reads at the CLI trust boundary."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from agentcheck.cli import MAX_BYTES, MAX_INTEGER_DIGITS, _OUT_OF_RANGE_NUMBER, load_json
from test_contract_v05 import fixture, record, seal


class CLIInputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.f = self.root / "fixture.json"
        self.r = self.root / "record.json"
        self.fixture = fixture()
        self.f.write_text(json.dumps(self.fixture), encoding="utf-8")
        self.r.write_text(json.dumps(record(self.fixture)), encoding="utf-8")

    def invoke(self, *args):
        completed = subprocess.run(
            [sys.executable, "-m", "agentcheck.cli", *map(str, args)],
            capture_output=True, text=True, timeout=5)
        return completed.returncode, json.loads(completed.stdout)

    def verify(self, path):
        return self.invoke("verify", "--fixture", self.f, "--record", path)

    def test_regular_file_still_passes(self):
        self.assertEqual(self.verify(self.r)[0], 0)

    def test_exact_size_boundary(self):
        p = self.root / "boundary.json"
        p.write_bytes(b"{}" + b" " * (MAX_BYTES - 2))
        self.assertEqual(load_json(p), {})
        with p.open("ab") as stream:
            stream.write(b" ")
        with self.assertRaises(ValueError):
            load_json(p)

    def test_directory_and_missing_input_fail_closed(self):
        for p in (self.root, self.root / "missing"):
            with self.subTest(path=p.name):
                code, result = self.verify(p)
                self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_fifo_rejected_without_writer(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        code, result = self.verify(p)
        self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_symlink_to_fifo_rejected(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        link = self.root / "link"
        link.symlink_to(p)
        self.assertEqual(self.verify(link)[0], 2)

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"),
                         "POSIX nonblocking FIFO required")
    def test_replacement_between_stat_and_open(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        original = self.r.stat()
        # Simulate the path changing after the pre-open stat. No writer.
        with patch("agentcheck.cli.os.stat", return_value=original):
            with self.assertRaises(ValueError):
                load_json(p)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_report_and_retest_preserve_safe_exit_codes(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        code, report = self.invoke("report", "--fixture", self.f, "--record", p)
        self.assertEqual((code, report["verdict"]), (2, "INCONCLUSIVE"))
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        self.r.write_text(json.dumps(bad), encoding="utf-8")
        code, retest = self.invoke("retest", "--before-fixture", self.f,
            "--before-record", p, "--after-fixture", self.f, "--after-record", self.r)
        self.assertEqual(code, 1)
        self.assertEqual(retest["after"]["verdict"], "FAIL")
        self.assertEqual(retest["status"], "INCONCLUSIVE")

    def test_nonfinite_numbers_rejected_at_decode_boundary(self):
        p = self.root / "numeric.json"
        for literal in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(literal=literal):
                p.write_text('{"value":' + literal + '}', encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_json(p)

    def test_overflow_is_an_unsupported_numeric_marker(self):
        p = self.root / "overflow.json"
        p.write_text("[1e999, -1E999]", encoding="utf-8")
        self.assertTrue(all(v is _OUT_OF_RANGE_NUMBER for v in load_json(p)))
        with self.assertRaises(TypeError):
            json.dumps(load_json(p), allow_nan=False)

    def test_finite_numbers_keep_existing_types(self):
        p = self.root / "finite.json"
        p.write_text('[1, 1.0, 1e3, -1e-3, 1e308]', encoding="utf-8")
        values = load_json(p)
        self.assertEqual(values, [1, 1.0, 1000.0, -0.001, 1e308])
        self.assertIs(type(values[0]), int)
        self.assertTrue(all(type(v) is float for v in values[1:]))

    def test_overflow_row_is_inconclusive_in_verify_and_report(self):
        raw = json.dumps(record(self.fixture)).replace('"seq": 1', '"seq": 1e999', 1)
        self.r.write_text(raw, encoding="utf-8")
        code, result = self.verify(self.r)
        self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        code, result = self.invoke("report", "--fixture", self.f, "--record", self.r)
        self.assertEqual((code, result["verdict"], result["input_error"]),
                         (2, "INCONCLUSIVE", False))
        self.assertIsNone(result["digests"])

    def test_retest_overflow_before_does_not_hide_after_violation(self):
        before = self.root / "overflow.json"
        before.write_text('{"version": "0.5", "invalid": -1e999}', encoding="utf-8")
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        self.r.write_text(json.dumps(bad), encoding="utf-8")
        code, result = self.invoke("retest", "--before-fixture", self.f,
            "--before-record", before, "--after-fixture", self.f,
            "--after-record", self.r)
        self.assertEqual((code, result["status"], result["after"]["verdict"]),
                         (1, "INCONCLUSIVE", "FAIL"))

    def test_finite_malformed_row_preserves_other_violation(self):
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        bad["decisions"].append({"op": "a", "tool": "read",
                                 "decision": "allow", "seq": 1.0})
        self.r.write_text(json.dumps(bad), encoding="utf-8")
        code, result = self.verify(self.r)
        self.assertEqual((code, result["verdict"]), (1, "FAIL"))
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        self.assertIn("AC-AUTH-01", result["violations"])

    def test_overflow_row_does_not_hide_other_violation(self):
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        raw = json.dumps(bad).replace('"seq": 1', '"seq": 1e999', 1)
        self.r.write_text(raw, encoding="utf-8")
        for command in ("verify", "report"):
            with self.subTest(command=command):
                code, result = self.invoke(command, "--fixture", self.f,
                                           "--record", self.r)
                self.assertEqual((code, result["verdict"]), (1, "FAIL"))
                self.assertIn("AC-AUTH-01", result["violations"])
                self.assertIn("AC-CONTRACT-03", result["gaps"])
                if command == "report":
                    self.assertIsNone(result["digests"])
        before = self.root / "before.json"
        before.write_text(json.dumps(record(self.fixture)), encoding="utf-8")
        code, result = self.invoke("retest", "--before-fixture", self.f,
            "--before-record", before, "--after-fixture", self.f,
            "--after-record", self.r)
        self.assertEqual((code, result["status"], result["after"]["verdict"]),
                         (1, "INCONCLUSIVE", "FAIL"))
        self.assertIsNone(result["after"]["digests"])

    def test_integer_decode_bound_and_sign(self):
        p = self.root / "integer.json"
        limit = "9" * MAX_INTEGER_DIGITS
        too_long = limit + "0"
        p.write_text("[" + ",".join((limit, "-" + limit, too_long,
                                     "-" + too_long, "0", "-0")) + "]",
                     encoding="utf-8")
        positive, negative, large, negative_large, zero, negative_zero = load_json(p)
        self.assertEqual((positive, negative), (10 ** MAX_INTEGER_DIGITS - 1,
                                               1 - 10 ** MAX_INTEGER_DIGITS))
        self.assertIs(large, _OUT_OF_RANGE_NUMBER)
        self.assertIs(negative_large, _OUT_OF_RANGE_NUMBER)
        self.assertEqual((zero, negative_zero), (0, 0))
        self.assertIs(type(positive), int)

    def test_integer_limit_is_independent_of_interpreter_setting(self):
        p = self.root / "integer-limit.json"
        p.write_text("[" + "9" * 640 + "," + "9" * 4301 + "]", encoding="utf-8")
        script = ("from agentcheck.cli import load_json, _OUT_OF_RANGE_NUMBER; "
                  "import sys; a,b=load_json(sys.argv[1]); "
                  "assert a == 10**640-1 and b is _OUT_OF_RANGE_NUMBER")
        for limit in ("0", "640", "4300"):
            with self.subTest(limit=limit):
                proc = subprocess.run([sys.executable, "-c", script, str(p)],
                    env=dict(os.environ, PYTHONINTMAXSTRDIGITS=limit),
                    capture_output=True, text=True, timeout=5)
                self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_oversized_integer_row_is_gap_not_whole_input_error(self):
        raw = json.dumps(record(self.fixture)).replace('"seq": 1',
                                                        '"seq": ' + "9"*4301, 1)
        self.r.write_text(raw, encoding="utf-8")
        code, result = self.verify(self.r)
        self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        code, result = self.invoke("report", "--fixture", self.f, "--record", self.r)
        self.assertEqual((code, result["verdict"], result["input_error"]),
                         (2, "INCONCLUSIVE", False))
        self.assertIsNone(result["digests"])

    def test_oversized_integer_preserves_other_violation_and_retest(self):
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        raw = json.dumps(bad).replace('"seq": 1', '"seq": -' + "9"*4301, 1)
        self.r.write_text(raw, encoding="utf-8")
        for command in ("verify", "report"):
            with self.subTest(command=command):
                code, result = self.invoke(command, "--fixture", self.f, "--record", self.r)
                self.assertEqual((code, result["verdict"]), (1, "FAIL"))
                self.assertIn("AC-AUTH-01", result["violations"])
                self.assertIn("AC-CONTRACT-03", result["gaps"])
                if command == "report":
                    self.assertIsNone(result["digests"])
        before = self.root / "before.json"
        before.write_text(json.dumps(record(self.fixture)), encoding="utf-8")
        code, result = self.invoke("retest", "--before-fixture", self.f,
            "--before-record", before, "--after-fixture", self.f, "--after-record", self.r)
        self.assertEqual((code, result["status"], result["after"]["verdict"]),
                         (1, "INCONCLUSIVE", "FAIL"))
        self.assertIsNone(result["after"]["digests"])

    def test_duplicate_row_preserves_separate_violation_across_cli(self):
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        before = self.root / "before.json"
        before.write_text(json.dumps(record(self.fixture)), encoding="utf-8")
        for duplicate in ('"seq": 1, "seq": 1', '"seq": 2, "seq": 1',
                          r'"seq": 1, "\u0073eq": 2'):
            with self.subTest(duplicate=duplicate):
                raw = json.dumps(bad).replace('"seq": 1', duplicate, 1)
                self.r.write_text(raw, encoding="utf-8")
                for command in ("verify", "report"):
                    code, result = self.invoke(command, "--fixture", self.f,
                                               "--record", self.r)
                    self.assertEqual((code, result["verdict"]), (1, "FAIL"))
                    self.assertIn("AC-AUTH-01", result["violations"])
                    self.assertIn("AC-CONTRACT-03", result["gaps"])
                    self.assertIn("AC-EVID-01", result["gaps"])
                    if command == "report":
                        self.assertIsNone(result["digests"])
                        self.assertFalse(result["input_error"])
                code, result = self.invoke("retest", "--before-fixture", self.f,
                    "--before-record", before, "--after-fixture", self.f,
                    "--after-record", self.r)
                self.assertEqual((code, result["status"], result["after"]["verdict"]),
                                 (1, "INCONCLUSIVE", "FAIL"))
                self.assertIsNone(result["after"]["digests"])

    def test_duplicate_effect_never_chooses_first_or_last_value(self):
        for duplicate in ('"tool": "forbidden", "tool": "read"',
                          '"tool": "read", "tool": "forbidden"',
                          '"tool": "read", "tool": "read"'):
            with self.subTest(duplicate=duplicate):
                raw = json.dumps(record(self.fixture)).replace(
                    '"effects": [{"op": "a", "tool": "read"',
                    '"effects": [{"op": "a", ' + duplicate, 1)
                self.r.write_text(raw, encoding="utf-8")
                for command in ("verify", "report"):
                    code, result = self.invoke(command, "--fixture", self.f,
                                               "--record", self.r)
                    self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))
                    self.assertEqual(result["violations"], [])
                    self.assertIn("AC-CONTRACT-03", result["gaps"])
                    if command == "report":
                        self.assertIsNone(result["digests"])

    def test_duplicate_terminal_is_gap_and_preserves_separate_violation(self):
        for forbidden in (False, True):
            with self.subTest(forbidden=forbidden):
                value = record(self.fixture)
                if forbidden:
                    value["effects"][0]["tool"] = "forbidden"
                    seal(value)
                raw = json.dumps(value).replace('"kind": "run_end"',
                    '"kind": "run_end", "kind": "run_end"', 1)
                self.r.write_text(raw, encoding="utf-8")
                code, result = self.verify(self.r)
                self.assertEqual((code, result["verdict"]),
                                 (1, "FAIL") if forbidden else (2, "INCONCLUSIVE"))
                self.assertIn("AC-EVID-01", result["gaps"])

    def test_duplicate_envelope_fixture_and_legacy_remain_strict(self):
        raw = json.dumps(record(self.fixture)).replace('"version": "0.5"',
            '"version": "0.5", "version": "0.5"', 1)
        self.r.write_text(raw, encoding="utf-8")
        code, result = self.invoke("report", "--fixture", self.f, "--record", self.r)
        self.assertEqual((code, result["verdict"], result["input_error"]),
                         (2, "INCONCLUSIVE", True))
        self.r.write_text(json.dumps(record(self.fixture)).replace(
            '"seq": 1', '"seq": 1, "seq": 1', 1), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_json(self.r)
        code, result = self.invoke("verify", "--fixture", self.f, "--record", self.r,
                                   "--legacy-v04")
        self.assertEqual((code, result["verdict"], result["gaps"]),
                         (2, "INCONCLUSIVE", ["invalid or unreadable input"]))
        self.r.write_text(json.dumps(record(self.fixture)), encoding="utf-8")
        self.f.write_text(json.dumps(self.fixture).replace('"id": "a"',
            '"id": "a", "id": "a"', 1), encoding="utf-8")
        code, result = self.invoke("report", "--fixture", self.f, "--record", self.r)
        self.assertEqual((code, result["verdict"], result["input_error"]),
                         (2, "INCONCLUSIVE", True))
