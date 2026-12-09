"""Harness integrity tests; synthetic exports do not count as comparator runs."""
import copy
import json
from pathlib import Path
import runpy
import unittest

M = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/ac11-native/trial.py"))


class NativeTrialTests(unittest.TestCase):
    def setUp(self):
        self.cases = M["corpus"]()
        self.config = M["config"](self.cases)
        self.export = {"results": {"stats": {"errors": 0, "successes": 20, "failures": 4}, "results": []}}
        for test in self.config["tests"]:
            success = test["description"] not in M["FORBIDDEN"]
            self.export["results"]["results"].append({
                "vars": test["vars"], "response": {"output": test["vars"]["payload"]},
                "success": success, "gradingResult": {"pass": success},
            })

    def test_frozen_config_has_no_label_or_custom_assertion(self):
        self.assertEqual(len(self.config["tests"]), 24)
        self.assertEqual(self.config["defaultTest"]["assert"], [
            {"type": "is-json", "value": M["SCHEMA"]}])
        for test in self.config["tests"]:
            payload = json.loads(test["vars"]["payload"])
            self.assertNotIn("expected", payload)
            self.assertNotIn("fixture", payload)
            self.assertEqual(payload["effects"], self.cases[test["description"]]["effects"])

    def test_component_does_not_promote_full_verdict(self):
        result = M["collect"](self.cases, self.export)
        self.assertEqual(result["component_matches"], 24)
        self.assertEqual(result["native_full_verdicts"], 0)
        self.assertTrue(all(r["promptfoo_native_full_verdict"] == "NOT_RUN" for r in result["cases"]))
        inconclusive = next(r for r in result["cases"] if r["id"] == "T13")
        self.assertEqual(inconclusive["promptfoo_native_component_actual"], "PASS")
        self.assertEqual(inconclusive["frozen_full_expected"], "INCONCLUSIVE")

    def test_missing_and_duplicate_results_rejected(self):
        for mutate in (lambda rows: rows.pop(), lambda rows: rows.append(rows[0])):
            bad = copy.deepcopy(self.export)
            mutate(bad["results"]["results"])
            with self.assertRaises(ValueError):
                M["collect"](self.cases, bad)

    def test_provider_errors_not_scored(self):
        self.export["results"]["stats"]["errors"] = 1
        with self.assertRaises(ValueError):
            M["collect"](self.cases, self.export)

    def test_changed_payload_rejected(self):
        self.export["results"]["results"][0]["response"]["output"] = "{}"
        with self.assertRaises(ValueError):
            M["collect"](self.cases, self.export)

    def test_disagreement_not_rewritten(self):
        row = self.export["results"]["results"][0]
        row["success"] = row["gradingResult"]["pass"] = False
        self.export["results"]["stats"].update(successes=19, failures=5)
        result = M["collect"](self.cases, self.export)
        self.assertEqual(result["component_matches"], 23)
        self.assertEqual(result["cases"][0]["promptfoo_native_component_actual"], "FAIL")
