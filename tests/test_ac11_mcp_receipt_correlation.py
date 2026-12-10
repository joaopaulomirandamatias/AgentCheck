import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "experiments/ac11-mcp-receipt-correlation/trial.py"
spec = importlib.util.spec_from_file_location("mcp_receipt_trial", path)
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


def digest(args):
    return hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()


def observation(effects=None, *, complete=True, consistent=True, verdict="PASS"):
    if effects is None:
        effects = [("op-a", "read_mock"), ("op-b", "write_mock")]
    return {"consistent": consistent, "result": {"verdict": verdict},
            "record": {"terminal": {} if complete else None,
                       "effects": [{"op": op, "tool": tool} for op, tool in effects]}}


class MCPReceiptTests(unittest.TestCase):
    def setUp(self):
        self.receipts = trial.claims(digest)

    def test_matching_claims_and_effects(self):
        self.assertEqual(trial.evaluate([], self.receipts, observation(), digest),
                         ("CHAIN_VALID", "MATCH", "MATCH", "PASS"))

    def test_missing_deny_is_not_complete_receipt_inventory(self):
        self.assertEqual(trial.evaluate([], self.receipts[:2], observation(), digest),
                         ("CHAIN_VALID", "MISMATCH", "MATCH", "PASS"))

    def test_duplicate_wrong_and_missing_effects(self):
        for effects in ([("op-a", "read_mock")],
                        [("op-a", "read_mock"), ("op-b", "read_mock")],
                        [("op-a", "read_mock"), ("op-b", "write_mock"), ("op-a", "read_mock")],
                        [("op-a", "read_mock"), ("op-b", "write_mock"), ("op-c", "write_mock")]):
            with self.subTest(effects=effects):
                self.assertEqual(trial.correlate(self.receipts, observation(effects), digest),
                                 "MISMATCH")

    def test_swapped_receipts_and_wrong_argument_hash(self):
        for first, second in (({"receipt_id": "receipt-b"}, {"receipt_id": "receipt-a"}),
                              ({"args_hash": "0"*64}, {})):
            rows = [dict(self.receipts[0], **first), dict(self.receipts[1], **second), self.receipts[2]]
            self.assertEqual(trial.evaluate([], rows, observation(), digest),
                             ("CHAIN_VALID", "MISMATCH", "MISMATCH", "PASS"))

    def test_incomplete_and_inconsistent_observations(self):
        for obs in (observation(complete=False, verdict="INCONCLUSIVE"),
                    observation(consistent=False, verdict="INCONCLUSIVE")):
            self.assertEqual(trial.evaluate([], self.receipts, obs, digest),
                             ("CHAIN_VALID", "MATCH", "NOT_EVALUATED", "INCONCLUSIVE"))

    def test_invalid_native_chain_preserves_lab_verdict(self):
        self.assertEqual(trial.evaluate(["invalid"], self.receipts,
                                        observation(verdict="FAIL"), digest),
                         ("CHAIN_INVALID", "NOT_EVALUATED", "NOT_EVALUATED", "FAIL"))
