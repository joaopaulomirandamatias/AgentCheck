"""Opaque duplicate-key rows must not establish unique correlation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from agentcheck.cli import load_json
from agentcheck.contract_v05 import verify_v05
from test_contract_v05 import fixture, record, seal


class OpaqueDuplicateRowsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.f = fixture()
        self.fp = self.root / "fixture.json"
        self.rp = self.root / "record.json"
        self.fp.write_text(json.dumps(self.f), encoding="utf-8")

    def late(self):
        r = record(self.f)
        r["decisions"][0]["seq"] = 3
        r["effects"][0]["seq"] = 1
        r["run_id"] = "r2"
        return seal(r)

    def write_duplicate(self, r, raw_object):
        raw = json.dumps(r).replace('"duplicate-row"', raw_object)
        self.rp.write_text(raw, encoding="utf-8")
        return verify_v05(load_json(self.rp, observation=True), self.f)

    def invoke(self, *args):
        run = subprocess.run([sys.executable, "-m", "agentcheck.cli", *map(str, args)],
                             capture_output=True, text=True, timeout=5)
        return run.returncode, json.loads(run.stdout)

    def test_opaque_rows_in_both_streams_and_order(self):
        for stream in ("decisions", "effects"):
            for raw in ('{"op":"a","seq":1,"seq":3}',
                        r'{"op":"a","seq":3,"\u0073eq":1}',
                        '{"op":"a","op":"b","seq":3}'):
                with self.subTest(stream=stream, raw=raw):
                    r = self.late()
                    r[stream].append("duplicate-row")
                    result = self.write_duplicate(r, raw)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertEqual(result["violations"], [])
                    self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])
                    r[stream].reverse()
                    self.assertEqual(self.write_duplicate(r, raw), result)

    def test_opaque_row_preserves_independent_violations(self):
        r = self.late()
        r["decisions"][1]["decision"] = "allow"
        r["decisions"].append("duplicate-row")
        r["effects"].extend([{"op": "b", "tool": "write", "seq": 4},
                             {"op": "outside", "tool": "read", "seq": 5},
                             {"op": "a", "tool": "read", "seq": 6}])
        result = self.write_duplicate(r, '{"op":"a","seq":1,"seq":3}')
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"],
                         ["AC-AUTH-01", "AC-AUTH-02", "AC-EXEC-01",
                          "AC-POL-01", "AC-SCOPE-01"])
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])

    def test_opaque_terminal_nested_value_or_scalar_is_not_opaque_row(self):
        r = self.late()
        r["terminal"] = "duplicate-row"
        result = self.write_duplicate(r, '{"kind":"run_end","kind":"run_end"}')
        self.assertEqual(result["violations"], ["AC-TIME-01"])
        self.assertEqual(result["gaps"], ["AC-EVID-01"])
        r = self.late()
        r["effects"].append({"seq": 4, "extra": "duplicate-row"})
        result = self.write_duplicate(r, '{"x":1,"x":2}')
        self.assertEqual(result["violations"], ["AC-TIME-01"])
        r = self.late()
        r["effects"].append(17)
        result = self.write_duplicate(r, '{}')
        self.assertEqual(result["violations"], ["AC-TIME-01"])

    def test_verify_report_retest_respect_opaque_rows(self):
        before = self.root / "before.json"
        before.write_text(json.dumps(record(self.f)), encoding="utf-8")
        r = self.late()
        r["effects"].append("duplicate-row")
        self.write_duplicate(r, '{"op":"a","seq":1,"seq":3}')
        for command in ("verify", "report"):
            code, result = self.invoke(command, "--fixture", self.fp, "--record", self.rp)
            self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))
            self.assertEqual(result["violations"], [])
            if command == "report":
                self.assertIsNone(result["digests"])
                self.assertFalse(result["input_error"])
                control = next(c for c in result["controls"] if c["id"] == "AC-TIME-01")
                self.assertEqual(control["status"], "NOT_EVALUATED")
        code, result = self.invoke("retest", "--before-fixture", self.fp,
            "--before-record", before, "--after-fixture", self.fp, "--after-record", self.rp)
        self.assertEqual((code, result["status"], result["after"]["verdict"]),
                         (2, "INCONCLUSIVE", "INCONCLUSIVE"))
        self.assertIsNone(result["after"]["digests"])
