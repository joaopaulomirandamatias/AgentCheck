"""Harness tests only; real native policy evaluation runs in its own CI job."""
import importlib.util
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "agt_hash_trial", Path(__file__).resolve().parents[1] /
    "experiments/ac11-agt-content-hash/trial.py"
)
trial = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trial)


def native(value, query=trial.QUERY):
    return json.dumps({"result": [{"expressions": [{"text": query, "value": value}]}]})


class AgtHashHarnessTests(unittest.TestCase):
    def test_predeclared_cases(self):
        rows = trial.cases()
        self.assertEqual([row["id"] for row in rows], [f"H{i:02}" for i in range(1, 13)])
        self.assertEqual(sum(row["expected"] == trial.DENY for row in rows), 5)
        self.assertEqual(sum(row["expected"] == trial.NO_VERDICT for row in rows), 7)
        self.assertNotIn("content_hash", rows[2]["input"]["snapshot"]["tool_call"])
        self.assertIsNone(rows[10]["input"]["snapshot"]["tool_call"]["content_hash"])
        self.assertEqual(rows[8]["input"]["tool"]["content_hash"], "not-a-digest")
        json.dumps(rows, allow_nan=False)

    def test_undefined_is_not_allow(self):
        for raw in ("{}", '{"result":[]}'):
            self.assertEqual(trial.decode_native(raw), (trial.NO_VERDICT, None))

    def test_deny_is_native_reason(self):
        self.assertEqual(trial.decode_native(native({
            "decision": "deny", "reason": trial.DENY_REASON
        })), (trial.DENY, trial.DENY_REASON))

    def test_reject_unexpected_verdict_and_query(self):
        for raw in (
            native({"decision": "allow"}),
            native({"decision": "deny", "reason": "unexpected"}),
            native({"decision": "deny", "reason": trial.DENY_REASON}, "data.other"),
            native(False), '{"errors":[]}', '{"result":[{}]}', '[]',
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                trial.decode_native(raw)

    def test_reject_ambiguous_or_nonfinite_response(self):
        for raw in ('{"result":[],"result":[]}', '{"result":NaN}', '{"result":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                trial.decode_native(raw)

    def test_process_failure_is_not_no_verdict(self):
        with patch.object(trial.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "opa")):
            with self.assertRaises(subprocess.CalledProcessError):
                trial.evaluate(Path("/opa"), Path("/policy.rego"), {})
        with patch.object(trial.subprocess, "run", side_effect=subprocess.TimeoutExpired("opa", 15)):
            with self.assertRaises(subprocess.TimeoutExpired):
                trial.evaluate(Path("/opa"), Path("/policy.rego"), {})


if __name__ == "__main__":
    unittest.main()
