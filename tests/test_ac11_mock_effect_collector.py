import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "experiments/ac11-mock-effect-collector/trial.py"
SPEC = importlib.util.spec_from_file_location("mock_effect_trial", PATH)
trial = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trial)


class MockEffectCollectorTests(unittest.TestCase):
    def test_committed_insert_observed_and_rollback_absent(self):
        a, b = trial.PLAN
        self.assertEqual(trial.inventory(trial.collect((a,), (b,))), trial.inventory((a,)))
        self.assertEqual(trial.compare(trial.PLAN, trial.collect((a,), (b,))), "MISMATCH")

    def test_duplicate_multiplicity(self):
        a, b = trial.PLAN
        self.assertEqual(trial.compare(trial.PLAN, trial.collect((a, b, a))), "MISMATCH")

    def test_actual_session_and_value_correlated(self):
        a, b = trial.PLAN
        for changed in ((b[0], "session-b", b[2]), (b[0], b[1], "wrong")):
            with self.subTest(changed=changed):
                self.assertEqual(trial.compare(trial.PLAN, trial.collect((a, changed))), "MISMATCH")

    def test_unavailable_is_not_empty_or_match(self):
        self.assertIsNone(trial.collect(trial.PLAN, observer_available=False))
        self.assertEqual(trial.compare((), None), "NOT_EVALUATED")
        self.assertEqual(trial.compare((), trial.collect(())), "MATCH")

    def test_strict_rows_and_combined_bounds(self):
        a = trial.PLAN[0]
        for bad in ((["op", "session", "value"],), (("op", "session", False),), (a,) * 129):
            with self.subTest(bad=type(bad)), self.assertRaises(ValueError):
                trial.collect(bad)
        with self.assertRaises(ValueError):
            trial.collect((a,) * 128, (a,))
        with self.assertRaises(ValueError):
            trial.collect((), observer_available=1)

    def test_frozen_cases_and_no_full_verdict(self):
        result = trial.probe()
        self.assertEqual(result["total"], 9)
        self.assertEqual(result["matches"], 9)
        self.assertEqual(result["native_agt_verdict"], "NOT_RUN")
        self.assertEqual(result["full_governance_verdict"], "NOT_RUN")
        self.assertIsNone(result["rows"][7]["observed_count"])


if __name__ == "__main__":
    unittest.main()
