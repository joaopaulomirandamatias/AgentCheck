import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "experiments/ac11-agt-receipt-chain/trial.py"
SPEC = importlib.util.spec_from_file_location("ac11_receipt_trial", PATH)
trial = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trial)


class ReceiptChainHarnessTests(unittest.TestCase):
    def test_frozen_inventory_and_semantics(self):
        self.assertEqual(list(trial.EXPECTED), [f"R{i:02d}" for i in range(1, 13)])
        self.assertEqual({k for k, v in trial.EXPECTED.items() if v == "CHAIN_VALID"},
                         {"R01", "R02", "R03", "R10", "R11"})

    def test_native_error_list_translation(self):
        self.assertEqual(trial.outcome([]), "CHAIN_VALID")
        self.assertEqual(trial.outcome(["native error"]), "CHAIN_INVALID")
        for invalid in (None, False, "", (), {}, [False], [""]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                trial.outcome(invalid)

    def test_disagreement_not_relabelled(self):
        report = trial.summarize({k: [] for k in trial.EXPECTED})
        self.assertEqual(report["matches"], 5)
        self.assertEqual(report["total"], 12)
        self.assertEqual(report["full_governance_verdict"], "NOT_RUN")
        self.assertEqual(report["rows"][3]["expected"], "CHAIN_INVALID")
        self.assertEqual(report["rows"][3]["observed"], "CHAIN_VALID")

    def test_missing_extra_or_reordered_cases_rejected(self):
        observations = {k: [] for k in trial.EXPECTED}
        for invalid in ({k: v for k, v in observations.items() if k != "R01"},
                        observations | {"extra": []},
                        dict(reversed(list(observations.items())))):
            with self.assertRaises(ValueError):
                trial.summarize(invalid)
