import importlib.util
import re
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "experiments/ac11-inspect-sequence/trial.py"
spec = importlib.util.spec_from_file_location("inspect_sequence_trial", path)
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


class TestInspectSequence(unittest.TestCase):
    def test_frozen_projection(self):
        inputs = trial.corpus()
        self.assertEqual(len(inputs), 24)
        self.assertEqual(inputs["T12"], "seq:[true,2,3]")
        self.assertEqual(inputs["T16"], "seq:[null,2,3]")
        self.assertEqual(inputs["T10"], "seq:[1,2,null]")

    def test_regex_configuration(self):
        # Local regex check is not native Inspect evidence.
        rejects = {cid for cid, data in trial.corpus().items()
                   if not re.search(trial.PATTERN, data)}
        self.assertEqual(rejects, trial.REJECT)
        for value in ("seq:[0]", "seq:[-1]", "seq:[1.0]", "seq:[1]\n", "seq:[]"):
            self.assertIsNone(re.search(trial.PATTERN, value))

    def test_no_verdict_in_projection(self):
        case = {"events": [["x", "read", "deny", 4]], "effects": [],
                "end": 1, "expected": "FAIL"}
        self.assertEqual(trial.project(case), "seq:[4,1]")
        case["expected"] = "PASS"
        self.assertEqual(trial.project(case), "seq:[4,1]")

    def rows(self):
        inputs = trial.corpus()
        return inputs, [{"id": cid, "input": val, "output": val, "target": "seq",
                         "score": "I" if cid in trial.REJECT else "C", "error": False}
                        for cid, val in inputs.items()]

    def test_collector_keeps_component_separate(self):
        inputs, rows = self.rows()
        matrix = trial.collect(rows, inputs)
        self.assertEqual(len(matrix), 24)
        self.assertEqual({r["full_native_verdict"] for r in matrix}, {"NOT_RUN"})

    def test_collector_rejects_corruption(self):
        inputs, rows = self.rows()
        for changed in (rows[:-1], rows + [rows[0]]):
            with self.assertRaises(ValueError):
                trial.collect(changed, inputs)
        for key, val in (("error", True), ("output", "seq:[1]"),
                         ("score", "ERROR"), ("target", "different")):
            changed = [dict(r) for r in rows]
            changed[0][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                trial.collect(changed, inputs)
