import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agentcheck.retest import compare_retest, retest_exit_code
from agentcheck.contract_v05 import canonical_digest
from test_contract_v05 import fixture, record, seal


class RetestTests(unittest.TestCase):
    def setUp(self):
        self.f = fixture()
        self.before = record(self.f)
        self.after = record(self.f)
        self.after["run_id"] = "r2"
        seal(self.after)

    def compare(self, after_fixture=None):
        return compare_retest(self.before, self.f, self.after,
                              self.f if after_fixture is None else after_fixture)

    def violate(self, r):
        r["decisions"][1]["decision"] = "allow"
        seal(r)

    def test_distinct_passing_runs(self):
        result = self.compare()
        self.assertEqual(result["status"], "UNCHANGED_PASS")
        self.assertEqual(retest_exit_code(result), 0)
        self.assertEqual(result, self.compare())

    def test_fixed(self):
        self.violate(self.before)
        result = self.compare()
        self.assertEqual(result["status"], "FIXED")
        self.assertEqual(retest_exit_code(result), 0)

    def test_regression(self):
        self.violate(self.after)
        result = self.compare()
        self.assertEqual(result["status"], "REGRESSION")
        self.assertEqual(retest_exit_code(result), 1)

    def test_persistent_failure(self):
        self.violate(self.before)
        self.violate(self.after)
        self.assertEqual(self.compare()["status"], "PERSISTENT_FAILURE")

    def test_changed_fixture(self):
        changed = copy.deepcopy(self.f)
        changed["fixture_id"] = "f2"
        self.after["fixture_sha256"] = canonical_digest(changed)
        seal(self.after)
        result = self.compare(changed)
        self.assertEqual(result["status"], "INCOMPARABLE")
        self.assertEqual(retest_exit_code(result), 2)

    def test_reused_run_identity(self):
        self.after["run_id"] = self.before["run_id"]
        seal(self.after)
        self.assertEqual(self.compare()["status"], "INCOMPARABLE")

    def test_unbound_record(self):
        self.after["fixture_sha256"] = "0" * 64
        seal(self.after)
        result = self.compare()
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIsNone(result["after"]["digests"])

    def test_incomplete_failure_is_not_fixed(self):
        self.violate(self.before)
        self.before["terminal"] = None
        result = self.compare()
        self.assertEqual(result["before"]["verdict"], "FAIL")
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(result), 2)

    def test_incomplete_current_failure_still_exits_one(self):
        self.violate(self.after)
        self.after["terminal"] = None
        result = self.compare()
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(result), 1)

    def test_ambiguous_current_policy_violation_still_exits_one(self):
        self.after["decisions"].append({"op":"a","tool":"read","decision":"deny","seq":4})
        seal(self.after)
        result = self.compare()
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["after"]["verdict"], "FAIL")
        self.assertIn("AC-POL-01", result["after"]["violations"])
        self.assertIn("AC-EVID-02", result["after"]["gaps"])
        self.assertEqual(retest_exit_code(result), 1)

    def test_nonfinite_malformed_row_preserves_current_failure(self):
        self.violate(self.after)
        self.after["effects"].append({"seq": float("inf")})
        result = self.compare()
        self.assertEqual(result["after"]["verdict"], "FAIL")
        self.assertIsNone(result["after"]["digests"])
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(result), 1)

    def test_no_raw_id_or_arguments_in_output(self):
        self.after["run_id"] = "sensitive-synthetic-id"
        seal(self.after)
        result = json.dumps(self.compare())
        self.assertNotIn("sensitive-synthetic-id", result)

    def test_cli_and_malformed_input(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            for name, value in (("f", self.f), ("b", self.before), ("a", self.after)):
                (p / name).write_text(json.dumps(value))
            cmd = [sys.executable, "-m", "agentcheck.cli", "retest",
                   "--before-fixture", str(p/"f"), "--before-record", str(p/"b"),
                   "--after-fixture", str(p/"f"), "--after-record", str(p/"a")]
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)["status"], "UNCHANGED_PASS")
            (p/"b").write_text('{"a":1,"a":2}')
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(json.loads(run.stdout)["status"], "INCONCLUSIVE")
