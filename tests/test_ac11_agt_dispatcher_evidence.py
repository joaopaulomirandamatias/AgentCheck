"""Historical dispatcher observation consistency; not native execution or authentication."""
import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = runpy.run_path(str(ROOT / "experiments/ac11-agt-native-dispatcher/trial.py"))
OBS = ROOT / "docs/research/ac11-agt-dispatcher-observation-20261210.json"


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate member")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("nonfinite constant")


def canonical(value):
    # JSON serialization preserves bool vs int and int vs float distinctions.
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


class HistoricalDispatcherEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.observation = json.loads(OBS.read_text(encoding="utf-8"),
                                      object_pairs_hook=unique_members,
                                      parse_constant=reject_constant)
        self.result = self.observation["result"]

    def test_source_binding(self):
        source = {key: value for key, value in self.observation.items()
                  if key != "result"}
        expected = {
            "source_commit": "f5cc4e432d98817938da32eae6786cb26950c4d9",
            "run_id": 48559390862,
            "job_id": 149197293984,
            "source_kind": "transcribed_exact_ci_job_json",
            "opa_version": "1.23.1",
            "opa_asset_sha256": "28e00fd0db09f55ebed607fbb8b94071ade8a01b98827a8133657b576220e237",
            "harness_test_methods_passed": 10,
            "artifact": {
                "id": 16413260463,
                "size_in_bytes": 3351,
                "reported_sha256": "81a85e159e62d23090ca19c8e9f08a33f3faac610e80d2381440c6dfd5774d86",
                "independently_rehashed": False
            }
        }
        self.assertEqual(canonical(source), canonical(expected))

    def test_frozen_inputs_and_predictions(self):
        fields = ("id", "tool", "snapshot", "config", "expected")
        cases = [{key: row[key] for key in fields} for row in self.result["cases"]]
        self.assertEqual(canonical(cases), canonical(TRIAL["cases"]()))

    def test_exact_observed_decisions_and_scope(self):
        # Transcribed from job 149197293984, not inferred from predictions.
        actual = [
            ("allow", None), ("deny", TRIAL["HASH_DENY"]),
            ("deny", TRIAL["HASH_DENY"]), ("allow", None),
            ("allow", None), ("allow", None),
            ("deny", TRIAL["BUDGET_DENY"]), ("deny", TRIAL["BUDGET_DENY"]),
            ("deny", TRIAL["HASH_DENY"]), ("allow", None),
            ("deny", TRIAL["HASH_DENY"]), ("allow", None),
            ("deny", TRIAL["HASH_DENY"]),
        ]
        rows = [TRIAL["record"](case, {"status": "native_policy_decision",
                                       "decision": decision, "reason": reason})
                for case, (decision, reason) in zip(TRIAL["cases"](), actual, strict=True)]
        self.assertEqual(canonical(self.result), canonical(TRIAL["summarize"](rows)))

    def test_strict_json_boundary(self):
        for raw in ('{"x":1,"x":1}', '{"x":{"a":1,"a":2}}', '{"x":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                json.loads(raw, object_pairs_hook=unique_members,
                           parse_constant=reject_constant)
        self.assertNotEqual(canonical(True), canonical(1))
        self.assertNotEqual(canonical(1), canonical(1.0))


if __name__ == "__main__":
    unittest.main()
