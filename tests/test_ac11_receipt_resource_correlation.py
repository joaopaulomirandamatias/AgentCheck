import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "experiments/ac11-receipt-resource-correlation/trial.py"
spec = importlib.util.spec_from_file_location("receipt_resource_trial", path)
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)

def digest(args):
    return hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()

class ReceiptResourceTests(unittest.TestCase):
    def setUp(self):
        self.receipts = trial.planned_receipts(digest)
        self.a = ("op-1", "session-a", "alpha")
        self.b = ("op-2", "session-a", "beta")

    def test_actual_commits_and_rollback(self):
        self.assertEqual(trial.evaluate([], self.receipts, trial.collector.collect((self.a,self.b)), digest),
                         ("CHAIN_VALID","MATCH","MATCH","MATCH"))
        self.assertEqual(trial.evaluate([], self.receipts, trial.collector.collect((self.a,), (self.b,)), digest),
                         ("CHAIN_VALID","MATCH","MISMATCH","MISMATCH"))

    def test_swapped_receipt_ids(self):
        self.receipts[0]["receipt_id"], self.receipts[1]["receipt_id"] = (
            self.receipts[1]["receipt_id"], self.receipts[0]["receipt_id"])
        self.assertEqual(trial.evaluate([], self.receipts, [self.a,self.b], digest),
                         ("CHAIN_VALID","MISMATCH","MATCH","MISMATCH"))

    def test_missing_deny_not_complete(self):
        self.assertEqual(trial.evaluate([], self.receipts[:2], [self.a,self.b], digest),
                         ("CHAIN_VALID","MISMATCH","MATCH","MATCH"))

    def test_no_evaluation_on_missing_observer_or_invalid_chain(self):
        self.assertEqual(trial.evaluate([], self.receipts, None, digest),
                         ("CHAIN_VALID","MATCH","NOT_EVALUATED","NOT_EVALUATED"))
        self.assertEqual(trial.evaluate(["invalid"], self.receipts, [self.a,self.b], digest),
                         ("CHAIN_INVALID","NOT_EVALUATED","MATCH","NOT_EVALUATED"))

    def test_duplicate_unknown_and_malformed_claims(self):
        for patch in ({"receipt_id":"receipt-b"}, {"receipt_id":"unknown"},
                      {"args_hash":"x"*64}, {"cedar_decision":"maybe"}, {"tool_name":"other"}):
            rows = [dict(self.receipts[0], **patch), *self.receipts[1:]]
            with self.subTest(patch=patch):
                self.assertEqual(trial.correlate([], rows, [self.a,self.b], digest), "MISMATCH")

    def test_actual_value_session_duplicate_and_denied_effect(self):
        for rows in ([self.a, ("op-2","session-a","wrong")],
                     [self.a, ("op-2","session-b","beta")],
                     [self.a,self.b,self.a], [self.a,self.b,("op-3","session-a","gamma")]):
            with self.subTest(rows=rows):
                self.assertEqual(trial.correlate([], self.receipts, rows, digest), "MISMATCH")

    def test_order_independence(self):
        self.assertEqual(trial.evaluate([], list(reversed(self.receipts)), [self.b,self.a], digest),
                         ("CHAIN_VALID","MATCH","MATCH","MATCH"))
