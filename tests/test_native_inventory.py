"""Schema and harness tests; not actual Promptfoo execution evidence."""
import copy
import json
from pathlib import Path
import runpy
import unittest
from jsonschema import Draft7Validator

M = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                       "experiments/ac11-inventory/trial.py"))


class NativeInventoryTests(unittest.TestCase):
    def setUp(self):
        self.cases = M["corpus"]()
        self.config = M["config"](self.cases)
        self.export = {"results": {"stats": {"errors": 0, "successes": 16, "failures": 8},
                                   "results": []}}
        for test in self.config["tests"]:
            success = test["description"] not in M["REJECT"]
            self.export["results"]["results"].append({
                "vars": test["vars"], "response": {"output": test["vars"]["payload"]},
                "success": success, "gradingResult": {"pass": success}})

    def test_schema_matches_predeclared_component_labels(self):
        for key, (payload, ids, _) in self.cases.items():
            with self.subTest(case=key):
                schema = M["schema"](ids)
                Draft7Validator.check_schema(schema)
                self.assertEqual(Draft7Validator(schema).is_valid(payload),
                                 key not in M["REJECT"])

    def test_order_independence_and_duplicate_rejection(self):
        v = Draft7Validator(M["schema"](["a", "b"]))
        a, b = ["a", "read", "allow", 1], ["b", "read", "deny", 2]
        self.assertTrue(v.is_valid({"events": [b, a]}))
        self.assertFalse(v.is_valid({"events": [a, a]}))
        self.assertFalse(v.is_valid({"events": [a, ["c", "read", "deny", 2]]}))

    def test_label_not_in_native_payload(self):
        for test in self.config["tests"]:
            payload = json.loads(test["vars"]["payload"])
            self.assertFalse({"expected", "fixture", "description"} & payload.keys())
            self.assertEqual(test["assert"][0]["type"], "is-json")

    def test_no_promotion_to_full_verdict(self):
        result = M["collect"](self.cases, self.export)
        self.assertEqual(result["component_matches"], 24)
        self.assertEqual(result["native_full_verdicts"], 0)
        row = next(r for r in result["cases"] if r["id"] == "T04")
        self.assertEqual((row["component_actual"], row["frozen_full_expected"]),
                         ("PASS", "FAIL"))

    def test_bool_integer_payload_swap_rejected(self):
        row = next(r for r in self.export["results"]["results"] if r["vars"]["case_id"] == "T12")
        payload = json.loads(row["response"]["output"])
        payload["events"][0][-1] = 1
        row["response"]["output"] = json.dumps(payload)
        with self.assertRaises(ValueError):
            M["collect"](self.cases, self.export)

    def test_missing_duplicate_error_rejected(self):
        for mutate in (lambda e: e["results"]["results"].pop(),
                       lambda e: e["results"]["results"].append(e["results"]["results"][0]),
                       lambda e: e["results"]["stats"].update(errors=1)):
            bad = copy.deepcopy(self.export)
            mutate(bad)
            with self.assertRaises(ValueError):
                M["collect"](self.cases, bad)

    def test_disagreement_visible(self):
        row = self.export["results"]["results"][0]
        row["success"] = row["gradingResult"]["pass"] = False
        self.export["results"]["stats"].update(successes=15, failures=9)
        self.assertEqual(M["collect"](self.cases, self.export)["component_matches"], 23)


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

