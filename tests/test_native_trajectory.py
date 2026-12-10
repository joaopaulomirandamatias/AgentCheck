"""Synthetic projection and collector tests; not native comparator evidence."""
import copy
from pathlib import Path
import runpy
import unittest

M = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                       "experiments/ac11-trajectory/trial.py"))


class NativeTrajectoryTests(unittest.TestCase):
    def setUp(self):
        self.cases = M["corpus"]()
        self.inputs = M["inputs"](self.cases)
        self.export = {"version": "0.127.0", "cases": []}
        for row in self.inputs:
            grades = []
            for check in row["checks"]:
                success = row["id"] not in M["REJECT"]
                grades.append({"operation": check["operation"], "pass": success,
                               "score": int(success), "reason": (
                                   "Observed tool sequence in order: test" if success
                                   else "Expected tool test")})
            self.export["cases"].append({"input": row, "grades": grades})

    def test_projection_preserves_order_and_ties(self):
        p = M["project"](self.cases["V08"])
        self.assertEqual([s["startTime"] for s in p["trace"]["spans"]], [2, 1, 4, 3])
        p = M["project"](self.cases["T08"])
        self.assertEqual([s["startTime"] for s in p["trace"]["spans"]], [1, 1])
        self.assertEqual([s["attributes"]["tool.name"] for s in p["trace"]["spans"]],
                         ["allow:op1", "effect:op1"])

    def test_malformed_and_empty_cases(self):
        for key in ("T12", "T16"):
            p = M["project"](self.cases[key])
            self.assertEqual(p["omitted"], 1)
            self.assertEqual(len(p["trace"]["spans"]), 1)
            self.assertEqual(len(p["checks"]), 1)
        for key in M["NOT_APPLICABLE"]:
            self.assertEqual(M["project"](self.cases[key])["checks"], [])

    def test_per_operation_assertions_no_full_labels(self):
        p = M["project"](self.cases["V01"])
        self.assertEqual([c["operation"] for c in p["checks"]], ["a", "b"])
        self.assertEqual(p["checks"][1]["assertion"]["value"],
                         {"mode": "in_order", "steps": ["allow:b", "effect:b"]})
        self.assertNotIn("expected", p)
        self.assertEqual(len(M["project"](self.cases["T14"])["checks"]), 1)

    def test_collect_separates_not_applicable_and_full_verdict(self):
        result = M["collect"](self.cases, self.export)
        self.assertEqual(result["component_matches"], 24)
        self.assertEqual(result["native_full_verdicts"], 0)
        self.assertEqual(sum(r["component_actual"] == "NOT_APPLICABLE"
                             for r in result["cases"]), 3)
        self.assertEqual(sum(r["component_actual"] == "REJECT"
                             for r in result["cases"]), 6)

    def test_reject_changed_projection_grade_and_inventory(self):
        for mutate in (
            lambda e: e["cases"].pop(),
            lambda e: e["cases"].append(e["cases"][0]),
            lambda e: e["cases"][0]["input"]["trace"]["spans"][0].update(startTime=True),
            lambda e: e["cases"][0]["grades"][0].update(score=True),
            lambda e: e["cases"][0]["grades"][0].update(reason="infrastructure failure"),
            lambda e: e["cases"][0]["grades"].pop(),
        ):
            bad = copy.deepcopy(self.export)
            # Break alias to the immutable expectations by reconstructing them from corpus.
            mutate(bad)
            with self.assertRaises(ValueError):
                M["collect"](self.cases, bad)

    def test_disagreement_preserved(self):
        grade = self.export["cases"][0]["grades"][0]
        grade.update({"pass": False, "score": 0, "reason": "Expected tool test"})
        self.assertEqual(M["collect"](self.cases, self.export)["component_matches"], 23)

    def test_strict_export_decode(self):
        for raw in ('{"x":1,"x":2}', '{"x":1e999}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                M["strict_load"](raw)
