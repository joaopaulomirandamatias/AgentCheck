"""Executable correctness checks for the NFR-04 measurement probe."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "examples" / "measure_v05_replay.py"
SPEC = importlib.util.spec_from_file_location("measure_v05_replay", PROBE)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


class ReferencePerformanceProbeTests(unittest.TestCase):
    def test_corpus_has_twenty_distinct_bounded_cases(self):
        cases = list(probe.corpus())
        self.assertEqual(len(cases), 20)
        self.assertEqual(len({row[0] for row in cases}), 20)
        self.assertEqual({row[1] for row in cases}, {1, 8, 32, 64, 128})
        self.assertEqual({row[2] for row in cases},
                         {"pass", "late", "missing-terminal", "unbound"})
        for case_id, size, variant, fixture, record in cases:
            with self.subTest(case=case_id):
                self.assertEqual(len(fixture["operations"]), size)
                self.assertEqual(len(record["decisions"]), size)
                self.assertEqual(len(record["effects"]), size)
                self.assertEqual(sorted(row["seq"] for row in
                                 record["decisions"] + record["effects"]),
                                 list(range(1, 2 * size + 1)))
                if variant == "unbound":
                    self.assertNotEqual(record["fixture_sha256"], probe.digest(fixture))
                else:
                    self.assertEqual(record["fixture_sha256"], probe.digest(fixture))

    def test_twenty_real_cli_invocations(self):
        result = subprocess.run([sys.executable, str(PROBE)], capture_output=True,
                                timeout=230)
        self.assertEqual(result.stderr, b"")
        summary = json.loads(result.stdout)
        self.assertEqual(summary["planned_cases"], 20)
        self.assertEqual(summary["executed_cases"], 20)
        self.assertTrue(summary["measurement_complete"])
        self.assertTrue(summary["all_expected"], summary)
        self.assertEqual([row["status"] for row in summary["cases"]], ["matched"] * 20)
        self.assertGreater(summary["elapsed_seconds"], 0)
        self.assertEqual(summary["within_target"], summary["elapsed_seconds"] < 60)
        # CI correctness is mandatory, but hosted timing is not a laptop gate.
        self.assertEqual(result.returncode, 0 if summary["within_target"] else 1)
        print("NFR04_PROBE " + json.dumps(summary, sort_keys=True))

    def test_wrong_result_and_timeout_cannot_count_as_success(self):
        wrong = subprocess.CompletedProcess([], 0,
                    stdout=b'{"contract_version":"0.5","verdict":"PASS","violations":[],"gaps":[]}', stderr=b"")
        with patch.object(probe.subprocess, "run", return_value=wrong):
            self.assertEqual(probe.run_case(".", "n1-late", 1, "late")["status"],
                             "wrong_result")
        wrong_version = subprocess.CompletedProcess([], 0,
                    stdout=b'{"contract_version":"0.4","verdict":"PASS","violations":[],"gaps":[]}',
                    stderr=b"")
        with patch.object(probe.subprocess, "run", return_value=wrong_version):
            self.assertEqual(probe.run_case(".", "n1-pass", 1, "pass")["status"],
                             "wrong_result")
        with patch.object(probe.subprocess, "run",
                          side_effect=subprocess.TimeoutExpired([], 10)):
            self.assertEqual(probe.run_case(".", "n1-pass", 1, "pass")["status"],
                             "execution_error")
        with patch.object(probe.subprocess, "run", return_value=wrong):
            summary = probe.measure()
        self.assertTrue(summary["measurement_complete"])
        self.assertFalse(summary["all_expected"])
        self.assertIsNone(summary["within_target"])
        self.assertEqual(probe.exit_code(summary), 1)
        with patch.object(probe.subprocess, "run",
                          side_effect=subprocess.TimeoutExpired([], 10)):
            summary = probe.measure()
        self.assertFalse(summary["measurement_complete"])
        self.assertEqual(summary["executed_cases"], 1)
        self.assertFalse(summary["all_expected"])
        self.assertIsNone(summary["within_target"])
        self.assertEqual(probe.exit_code(summary), 2)
