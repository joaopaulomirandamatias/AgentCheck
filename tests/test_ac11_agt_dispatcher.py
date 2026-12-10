"""Offline tests of the dispatcher experiment harness, not native-policy evidence."""
import json
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = runpy.run_path(str(ROOT / "experiments/ac11-agt-native-dispatcher/trial.py"))


class DispatcherHarnessTests(unittest.TestCase):
    def test_predeclared_inventory_and_scope(self):
        cases = TRIAL["cases"]()
        self.assertEqual([c["id"] for c in cases], [f"D{i:02d}" for i in range(1, 14)])
        self.assertEqual(sum(c["expected"] is not None for c in cases), 9)
        self.assertEqual(sum(c["expected"] == {"decision": "deny", "reason": TRIAL["BUDGET_DENY"]} for c in cases), 2)

    def test_absent_is_distinct_from_null(self):
        cases = TRIAL["cases"]()
        self.assertNotIn("content_hash", cases[2]["snapshot"]["tool_call"])
        self.assertIn("content_hash", cases[-1]["snapshot"]["tool_call"])
        self.assertIsNone(cases[-1]["snapshot"]["tool_call"]["content_hash"])
        self.assertNotIn("content_hash", cases[3]["tool"])

    def test_manifest_uses_local_stock_policy_and_no_custom_dispatch(self):
        case = TRIAL["cases"]()[1]
        manifest = TRIAL["manifest"](case)
        self.assertEqual(manifest["policies"]["stock"], {"type": "rego", "bundle": "./policy", "query": TRIAL["QUERY"]})
        self.assertEqual(manifest["tools"]["synthetic_read"], case["tool"])
        self.assertNotIn("annotators", manifest)
        self.assertNotIn("extends", manifest)

    def test_local_bundle_copies_exact_modules_and_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "upstream"
            lib.mkdir()
            for name in TRIAL["MODULES"]:
                (lib / (name + ".rego")).write_text(name, encoding="utf-8")
            (lib / "agt_default_test.rego").write_text("excluded", encoding="utf-8")
            directory = root / "case"
            directory.mkdir()
            case = TRIAL["cases"]()[5]
            path = TRIAL["prepare"](directory, lib, case)
            self.assertEqual(json.loads(path.read_text()), TRIAL["manifest"](case))
            policy = directory / "policy"
            self.assertEqual({p.stem for p in policy.glob("*.rego")}, set(TRIAL["MODULES"]))
            for name in TRIAL["MODULES"]:
                self.assertEqual((policy / (name + ".rego")).read_text(), name)
            self.assertEqual(json.loads((policy / "data.json").read_text())["agt"]["defaults"]["config"], case["config"])

    def test_runtime_errors_cannot_count_as_policy_denials(self):
        case = TRIAL["cases"]()[1]
        result = TRIAL["classify"]("deny", "runtime_error:policy_failed")
        self.assertEqual(result["status"], "runtime_or_host_error")
        self.assertFalse(TRIAL["record"](case, result)["match"])
        self.assertFalse(TRIAL["record"](case, {"status": "construction_error"})["match"])
        self.assertTrue(TRIAL["record"](case, TRIAL["classify"]("deny", TRIAL["HASH_DENY"]))["match"])

    def test_reason_and_decision_must_match_and_be_well_typed(self):
        case = TRIAL["cases"]()[7]
        self.assertFalse(TRIAL["record"](case, TRIAL["classify"]("deny", TRIAL["HASH_DENY"]))["match"])
        for decision, reason in [(True, None), ("unknown", None), ("deny", 3)]:
            with self.subTest(decision=decision, reason=reason), self.assertRaises(ValueError):
                TRIAL["classify"](decision, reason)

    def test_exploratory_rows_are_not_counted(self):
        rows = [TRIAL["record"](case, {"status": "construction_error"}) for case in TRIAL["cases"]()]
        report = TRIAL["summarize"](rows)
        self.assertEqual((report["scored"], report["matches"], report["exploratory"]), (9, 0, 4))
        self.assertEqual(report["full_governance_verdicts"], 0)
        self.assertIsNone(rows[-1]["match"])


if __name__ == "__main__":
    unittest.main()
