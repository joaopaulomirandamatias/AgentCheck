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

    def test_json_numeric_type_changes_rejected(self):
        row = next(r for r in self.export["results"]["results"] if r["vars"]["case_id"] == "T12")
        original = json.loads(row["response"]["output"])
        self.assertIs(type(original["events"][0][-1]), bool)
        for value in (1, 1.0):
            with self.subTest(value=value):
                payload = copy.deepcopy(original)
                payload["events"][0][-1] = value
                row["response"]["output"] = json.dumps(payload)
                with self.assertRaises(ValueError):
                    M["collect"](self.cases, self.export)


    def test_statistics_require_nonnegative_integer_counts(self):
        for field, value in (("errors", False), ("errors", 0.0),
                             ("successes", float(self.export["results"]["stats"]["successes"])),
                             ("failures", float(self.export["results"]["stats"]["failures"])),
                             ("errors", -1)):
            with self.subTest(field=field, value=value):
                bad = copy.deepcopy(self.export)
                bad["results"]["stats"][field] = value
                with self.assertRaises(ValueError):
                    M["collect"](self.cases, bad)


    def test_integer_to_float_payload_swap_rejected(self):
        row = next(r for r in self.export["results"]["results"] if r["vars"]["case_id"] == "T01")
        payload = json.loads(row["response"]["output"])
        self.assertIs(type(payload["events"][0][-1]), int)
        payload["events"][0][-1] = float(payload["events"][0][-1])
        row["response"]["output"] = json.dumps(payload)
        with self.assertRaises(ValueError):
            M["collect"](self.cases, self.export)
