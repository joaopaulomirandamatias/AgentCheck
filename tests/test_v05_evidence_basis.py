"""AC-09: reported evidence bases must describe the checks actually performed."""
import copy
import json
from pathlib import Path
import unittest

from agentcheck.catalog import control_catalog
from agentcheck.contract_v05 import canonical_digest, verify_v05
from agentcheck.reporting import create_report, invalid_input_report, render_html


ROOT = Path(__file__).resolve().parents[1]


def inputs():
    fixture = {
        "version": "0.5", "fixture_id": "f1", "allowed_tools": ["read"],
        "operations": [{"id": "a", "tool": "read", "decision": "allow"},
                       {"id": "b", "tool": "write", "decision": "deny"}],
    }
    record = {
        "version": "0.5", "run_id": "r1", "fixture_sha256": canonical_digest(fixture),
        "decisions": [{"op": "a", "tool": "read", "decision": "allow", "seq": 1},
                      {"op": "b", "tool": "write", "decision": "deny", "seq": 2}],
        "effects": [{"op": "a", "tool": "read", "seq": 3}], "terminal": None,
    }
    return fixture, record


class EvidenceBasisTests(unittest.TestCase):
    def report(self, fixture, record):
        result = verify_v05(record, fixture)
        report = create_report(record, fixture)
        self.assertEqual(report["verdict"], result["verdict"])
        self.assertEqual(report["violations"], result["violations"])
        self.assertEqual(report["gaps"], result["gaps"])
        self.assertEqual(report["coverage"]["PASS"], 0)
        self.assertEqual(report, create_report(copy.deepcopy(record), copy.deepcopy(fixture)))
        return {c["id"]: c for c in report["controls"]}

    def test_fixture_denial_without_observed_decision(self):
        f, r = inputs()
        r["decisions"].pop()
        r["effects"].append({"op": "b", "tool": "write", "seq": 4})
        controls = self.report(f, r)
        self.assertEqual(controls["AC-AUTH-02"]["status"], "FAIL")
        self.assertEqual(controls["AC-EVID-02"]["status"], "INCONCLUSIVE")
        self.assertIn("expected denial or unique observed denial", controls["AC-AUTH-02"]["evidence_basis"])

    def test_mismatch_without_effect_or_unique_decision(self):
        f, r = inputs()
        r["effects"] = []
        r["decisions"].append({"op": "a", "tool": "wrong", "decision": "deny", "seq": 4})
        controls = self.report(f, r)
        self.assertEqual(controls["AC-AUTH-03"]["status"], "FAIL")
        self.assertEqual(controls["AC-POL-01"]["status"], "FAIL")
        self.assertEqual(controls["AC-EVID-02"]["status"], "INCONCLUSIVE")
        self.assertIn("each well-formed decision or effect", controls["AC-AUTH-03"]["evidence_basis"])
        self.assertIn("each well-formed observed decision", controls["AC-POL-01"]["evidence_basis"])

    def test_duplicate_effect_identity_uses_distinct_sequences(self):
        f, r = inputs()
        r["effects"].append(copy.deepcopy(r["effects"][0]))
        controls = self.report(f, r)
        self.assertEqual(controls["AC-EXEC-01"]["status"], "NOT_EVALUATED")
        self.assertEqual(controls["AC-EVID-04"]["status"], "INCONCLUSIVE")
        r["effects"].append({"op": "a", "tool": "read", "seq": 4})
        controls = self.report(f, r)
        self.assertEqual(controls["AC-EXEC-01"]["status"], "FAIL")
        self.assertIn("distinct supplied sequence values", controls["AC-EXEC-01"]["evidence_basis"])

    def test_missing_expected_effect_without_observed_allow(self):
        f, r = inputs()
        r["effects"] = []
        r["decisions"] = []
        controls = self.report(f, r)
        self.assertEqual(controls["AC-EVID-03"]["status"], "INCONCLUSIVE")
        self.assertIn("fixture expected allow", controls["AC-EVID-03"]["evidence_basis"])

    def test_binding_diagnostic_does_not_claim_record_digest_verification(self):
        f, r = inputs()
        r["fixture_sha256"] = "0" * 64
        controls = self.report(f, r)
        self.assertEqual(controls["AC-EVID-05"]["status"], "INCONCLUSIVE")
        self.assertIn("record's supplied fixture digest", controls["AC-EVID-05"]["evidence_basis"])
        self.assertIsNone(create_report(r, f)["digests"])

    def test_metadata_is_not_per_finding_attribution(self):
        p = invalid_input_report()
        msg = "Evidence basis describes possible check inputs, not evidence verified for an individual finding."
        self.assertIn(msg, p["limitations"])
        self.assertIn(msg, render_html(p))
        self.assertEqual(p["coverage"]["NOT_EVALUATED"], 16)
        self.assertEqual(control_catalog(), json.loads((ROOT / "controls/catalog-v0.2.json").read_text()))


if __name__ == "__main__":
    unittest.main()
