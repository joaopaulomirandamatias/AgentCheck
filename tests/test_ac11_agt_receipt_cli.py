import importlib.util
import json
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "experiments/ac11-agt-receipt-cli/trial.py"
SPEC = importlib.util.spec_from_file_location("receipt_cli_trial", PATH)
trial = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trial)


class ReceiptCliHarnessTests(unittest.TestCase):
    def report(self, code=0):
        errors = ["native error"] if code else []
        return {"exit_code": code, "passed": code == 0, "total_receipts": 1,
                "receipts": [{"index": 0, "passed": not errors, "errors": errors}]}

    def test_mixed_text_and_json(self):
        for code in (0, 1):
            self.assertEqual(trial.parse_cli("diagnostic\n" + json.dumps(self.report(code), indent=2),
                                            code, 1), code)

    def test_runtime_errors_and_malformed_json(self):
        for raw, code in (("no JSON", 0), ("{\n}", 2), ("{\n}", 1),
                          ('{\n"passed": true, "passed": false\n}', 0)):
            with self.subTest(raw=raw, code=code), self.assertRaises(ValueError):
                trial.parse_cli(raw, code, 1)

    def test_inconsistent_results_rejected(self):
        for patch in ({"passed": 1}, {"exit_code": False}, {"total_receipts": True},
                      {"receipts": []},
                      {"receipts": [{"index": False, "passed": True, "errors": []}]},
                      {"receipts": [{"index": 0, "passed": True, "errors": ["error"]}]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                trial.parse_cli(json.dumps(self.report() | patch, indent=2), 0, 1)

    def test_frozen_predictions_and_disagreement(self):
        self.assertEqual(list(trial.EXPECTED), [f"C{i:02d}" for i in range(1, 11)])
        self.assertEqual(trial.EXPECTED["C05"], (0, "CHAIN_INVALID"))
        self.assertEqual(trial.EXPECTED["C06"], (0, "CHAIN_INVALID"))
        self.assertEqual(trial.EXPECTED["C07"], (1, "CHAIN_VALID"))
        report = trial.summarize({k: (0, 0, []) for k in trial.EXPECTED})
        self.assertEqual(report["matches"], 4)
        self.assertEqual(report["full_governance_verdict"], "NOT_RUN")
        self.assertFalse(report["rows"][4]["matches"])

    def test_missing_inventory_or_invalid_native_result(self):
        with self.assertRaises(ValueError):
            trial.summarize({})
        values = {k: (0, 0, []) for k in trial.EXPECTED}
        for invalid in ((False, 0, []), (0, 1, []), (1, 0, []), (0, 0, [False])):
            with self.assertRaises(ValueError):
                trial.summarize(values | {"C01": invalid})
