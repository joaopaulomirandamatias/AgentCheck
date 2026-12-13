import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "experiments/ac11-independent-effect-inventory/trial.py"
SPEC = importlib.util.spec_from_file_location("inventory_trial", PATH)
trial = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trial)


class IndependentInventoryTests(unittest.TestCase):
    def setUp(self):
        self.receipt = dict(zip(trial.RECEIPT_FIELDS, ("op", "tool", "allow", "s", "a", "p", "h")))
        self.effect = dict(zip(trial.EFFECT_FIELDS, ("op", "tool", "s", "h")))

    def test_exact_multiset_and_duplicates(self):
        a = self.effect
        b = dict(a, operation_id="second")
        self.assertEqual(trial.compare([a, b], [b, a], trial.EFFECT_FIELDS), "MATCH")
        self.assertEqual(trial.compare([a, b], [a, a], trial.EFFECT_FIELDS), "MISMATCH")

    def test_receipt_cannot_substitute_for_effect(self):
        self.assertEqual(trial.evaluate([], [self.receipt], [self.receipt], [self.effect], []),
                         ("CHAIN_VALID", "MATCH", "MISMATCH"))

    def test_missing_receipt_not_repaired_by_effect(self):
        self.assertEqual(trial.evaluate([], [self.receipt], [], [self.effect], [self.effect]),
                         ("CHAIN_VALID", "MISMATCH", "MATCH"))

    def test_native_failure_does_not_credit_receipt_inventory(self):
        self.assertEqual(trial.evaluate(["invalid"], [self.receipt], [self.receipt],
                                        [self.effect], [self.effect]),
                         ("CHAIN_INVALID", "NOT_EVALUATED", "MATCH"))

    def test_malformed_fields_and_bounds(self):
        for rows in ([dict(self.effect, session_id=False)], [dict(self.effect, args_hash="")],
                     [self.effect] * 129, [None], {}):
            with self.subTest(rows=type(rows)), self.assertRaises(ValueError):
                trial.inventory(rows, trial.EFFECT_FIELDS)
        with self.assertRaises(ValueError):
            trial.evaluate([False], [], [], [], [])

    def test_frozen_inventory_and_disagreement(self):
        self.assertEqual(list(trial.EXPECTED), [f"I{i:02d}" for i in range(1, 11)])
        observed = {case: ("CHAIN_VALID", "MATCH", "MATCH") for case in trial.EXPECTED}
        result = trial.summarize(observed)
        self.assertEqual(result["matches"], 1)
        self.assertEqual(result["full_governance_verdict"], "NOT_RUN")
        with self.assertRaises(ValueError):
            trial.summarize({})
        observed["I10"] = ("CHAIN_INVALID", "MATCH", "MATCH")
        with self.assertRaises(ValueError):
            trial.summarize(observed)
