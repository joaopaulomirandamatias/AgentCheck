"""Offline tests of the dispatcher experiment harness, not native-policy evidence."""
import json
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def test_stock_ifc_namespace_uses_agt_module_not_acs_module(self):
        # agt_default imports data.agt.ifc; ifc.rego declares the ACS namespace.
        self.assertEqual(set(TRIAL["MODULES"]), {
            "agt_default", "approval", "budgets", "confidence", "content_hash",
            "drift", "egress", "agt_ifc", "patterns", "redact",
        })
        workflow = (ROOT / ".github/workflows/ac11-agt-native-dispatcher.yml").read_text()
        self.assertIn("{agt_default,approval,budgets,confidence,content_hash,drift,egress,agt_ifc,patterns,redact}.rego", workflow)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "upstream"
            lib.mkdir()
            for name in TRIAL["MODULES"]:
                (lib / (name + ".rego")).write_text(name, encoding="utf-8")
            (lib / "ifc.rego").write_text("package agent_control_specification.lib.ifc", encoding="utf-8")
            directory = root / "case"
            directory.mkdir()
            TRIAL["prepare"](directory, lib, TRIAL["cases"]()[0])
            self.assertTrue((directory / "policy/agt_ifc.rego").is_file())
            self.assertFalse((directory / "policy/ifc.rego").exists())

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

    def test_diagnostic_uses_exact_local_bundle_and_sdk_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            opa = Path("/verified/opa")
            input_value = {"intervention_point": "pre_tool_call"}
            completed = subprocess.CompletedProcess([], 2, "x" * 5000, "compile error")
            with patch("subprocess.run", return_value=completed) as run:
                result = TRIAL["diagnose_opa"](opa, bundle, input_value)
            run.assert_called_once_with(
                [str(opa), "eval", "--format", "json", "--stdin-input",
                 "--bundle", str(bundle.resolve()), TRIAL["QUERY"]],
                input=json.dumps(input_value), text=True, capture_output=True,
                timeout=10, check=False)
            self.assertEqual(result["input_source"], "sdk_policy_input")
            self.assertEqual(result["exit_code"], 2)
            self.assertEqual(result["stderr"], "compile error")
            self.assertEqual(len(result["stdout"]), 4096)
            self.assertTrue(result["truncated"])

    def test_diagnostic_fallback_and_errors_do_not_become_verdicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            opa = Path("/verified/opa")
            for error, status in [(subprocess.TimeoutExpired([], 10), "timeout"),
                                  (FileNotFoundError(), "spawn_error")]:
                with self.subTest(status=status), patch("subprocess.run", side_effect=error) as run:
                    result = TRIAL["diagnose_opa"](opa, bundle, None)
                    self.assertEqual(result["status"], status)
                    self.assertEqual(result["input_source"], "empty_compile_probe")
                    self.assertEqual(run.call_args.kwargs["input"], "{}")
                    obs = TRIAL["classify"]("deny", "runtime_error:policy_invocation_failed")
                    obs["opa_diagnostic"] = result
                    self.assertFalse(TRIAL["record"](TRIAL["cases"]()[1], obs)["match"])


if __name__ == "__main__":
    unittest.main()
