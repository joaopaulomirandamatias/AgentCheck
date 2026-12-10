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

    def test_duplicate_payload_members_rejected_before_comparison(self):
        row = self.export["results"]["results"][0]
        original = row["response"]["output"]
        # Last value is the original; the ordinary decoder hides the first.
        for prefix in ('"events":null,', r'"\u0065vents":null,'):
            with self.subTest(prefix=prefix):
                row["response"]["output"] = "{" + prefix + original[1:]
                self.assertEqual(json.loads(row["response"]["output"]), json.loads(original))
                with self.assertRaisesRegex(ValueError, "duplicate JSON object member"):
                    M["collect"](self.cases, self.export)

    def test_duplicate_outer_export_members_rejected_by_cli(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        original = json.dumps(self.export)
        # An earlier error counter or grade is hidden by a later member.
        for old, replacement in (
            ('"errors": 0', '"errors": 1, "errors": 0'),
            ('"success": true', '"success": false, "success": true'),
            ('"errors": 0', r'"\u0065rrors": 1, "errors": 0'),
        ):
            with self.subTest(old=old, replacement=replacement), TemporaryDirectory() as tmp:
                raw = original.replace(old, replacement, 1)
                self.assertNotEqual(raw, original)
                self.assertEqual(json.loads(raw), self.export)
                path = Path(tmp) / "export.json"
                path.write_text(raw, encoding="utf-8")
                output = StringIO()
                with patch("sys.argv", ["trial.py", "collect", str(path)]), redirect_stdout(output):
                    with self.assertRaisesRegex(ValueError, "duplicate JSON object member"):
                        M["main"]()
                self.assertEqual(output.getvalue(), "")
                path.write_text(original, encoding="utf-8")
                with patch("sys.argv", ["trial.py", "collect", str(path)]), redirect_stdout(output):
                    M["main"]()
                self.assertEqual(json.loads(output.getvalue())["component_matches"], 24)

    def test_duplicate_nested_members_and_distinct_object_keys(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON object member"):
            M["load_export_json"]('{"outer":[{"x":1,"x":1}]}')
        self.assertEqual(M["load_export_json"]('{"a":{"x":1},"b":{"x":2}}'),
                         {"a": {"x": 1}, "b": {"x": 2}})
