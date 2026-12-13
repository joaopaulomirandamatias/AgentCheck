"""Typed output contracts include conservative fallback paths."""
import copy
import json
from pathlib import Path
from typing import get_type_hints, get_args, is_typeddict
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

from agentcheck.reporting import (ReportV01, ReportControlV01, ReportCoverageV01,
                                  CoverageStatus, create_report, invalid_input_report, render_html)
from agentcheck.retest import (RetestResultV01, RetestRunV01, RetestStatusV01,
                               compare_retest, retest_exit_code)
from agentcheck.record_digest import ContentDigests
from test_contract_v05 import fixture, record, seal


class TypedDerivedOutputTests(unittest.TestCase):
    def test_report_types_match_schema(self):
        schema = json.loads((Path(__file__).resolve().parents[1] /
                             "schemas/report-v0.1.schema.json").read_text())
        props = schema["properties"]
        for cls, required in (
            (ReportV01, schema["required"]),
            (ReportControlV01, props["controls"]["items"]["required"]),
            (ReportCoverageV01, props["coverage"]["required"]),
            (ContentDigests, props["digests"]["anyOf"][1]["required"]),
        ):
            self.assertTrue(is_typeddict(cls))
            self.assertEqual(cls.__required_keys__, frozenset(required))
            self.assertFalse(cls.__optional_keys__)
        self.assertEqual(set(get_args(CoverageStatus)), set(props["coverage"]["required"]))
        for fn in (create_report, invalid_input_report):
            self.assertIs(get_type_hints(fn)["return"], ReportV01)
        self.assertIs(get_type_hints(render_html)["report"], ReportV01)

    def test_report_fallbacks_keep_wire_shape_and_fresh_containers(self):
        f = fixture()
        r = record(f)
        r["effects"].append({"op": "b", "tool": "write", "seq": 4})
        r["effects"].append({"seq": float("inf")})
        r["terminal"] = None
        schema = json.loads((Path(__file__).resolve().parents[1] /
                             "schemas/report-v0.1.schema.json").read_text())
        for report, verdict, error in ((invalid_input_report(), "INCONCLUSIVE", True),
                                       (create_report(r, f), "FAIL", False)):
            self.assertIs(type(report), dict)
            Draft202012Validator(schema).validate(report)
            self.assertEqual(report["verdict"], verdict)
            self.assertIs(report["input_error"], error)
            self.assertIsNone(report["digests"])
            self.assertEqual(report["coverage"]["PASS"], 0)
            self.assertEqual(json.loads(json.dumps(report)), report)
        a = invalid_input_report()
        a["controls"].clear()
        a["limitations"].clear()
        self.assertEqual(len(invalid_input_report()["controls"]), 16)
        self.assertTrue(invalid_input_report()["limitations"])

    def test_retest_types_and_exception_fallback(self):
        self.assertTrue(is_typeddict(RetestResultV01))
        self.assertEqual(RetestResultV01.__required_keys__,
                         frozenset({"retest_version", "status", "reason", "before", "after", "limitation"}))
        self.assertEqual(RetestRunV01.__required_keys__,
                         frozenset({"contract_version", "verdict", "violations", "gaps", "digests"}))
        self.assertEqual(set(get_args(RetestStatusV01)),
                         {"FIXED", "REGRESSION", "PERSISTENT_FAILURE", "UNCHANGED_PASS",
                          "INCOMPARABLE", "INCONCLUSIVE"})
        self.assertIs(get_type_hints(compare_retest)["return"], RetestResultV01)
        self.assertIs(get_type_hints(retest_exit_code)["result"], RetestResultV01)
        with patch("agentcheck.retest.verify_v05", side_effect=ValueError("synthetic")):
            result = compare_retest(None, None, None, None)
        expected = {"contract_version": "0.5", "verdict": "INCONCLUSIVE",
                    "violations": [], "gaps": ["invalid input"], "digests": None}
        self.assertEqual(result["before"], expected)
        self.assertEqual(result["after"], expected)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(result), 2)
        result["before"]["gaps"].append("synthetic")
        self.assertEqual(result["after"], expected)

    def test_retest_digest_failure_preserves_independent_current_violation(self):
        f = fixture()
        before = record(f)
        after = copy.deepcopy(before)
        after["run_id"] = "r2"
        after["decisions"][1]["decision"] = "allow"
        seal(after)
        after["effects"].append({"seq": float("inf")})
        result = compare_retest(before, f, after, f)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["after"]["verdict"], "FAIL")
        self.assertIn("invalid canonical input", result["after"]["gaps"])
        self.assertIsNone(result["after"]["digests"])
        self.assertEqual(retest_exit_code(result), 1)
        self.assertEqual(json.loads(json.dumps(result)), result)
