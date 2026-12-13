"""Catalog/report metadata follows the conservative v0.5 ambiguity rules."""
import json
from pathlib import Path
import unittest

from agentcheck.catalog import control_catalog
from agentcheck.contract_v05 import canonical_digest, verify_v05
from agentcheck.reporting import create_report, render_html

ROOT = Path(__file__).resolve().parents[1]


def late_record(expected="allow"):
    fixture = {"version": "0.5", "fixture_id": "fixture", "allowed_tools": ["read"],
               "operations": [{"id": "synthetic-op", "tool": "read", "decision": expected}]}
    record = {"version": "0.5", "run_id": "synthetic-run", "fixture_sha256": canonical_digest(fixture),
              "decisions": [{"op": "synthetic-op", "tool": "read", "decision": "allow", "seq": 2}],
              "effects": [{"op": "synthetic-op", "tool": "read", "seq": 1}], "terminal": None}
    return fixture, record


class AmbiguityEvidenceBasisTests(unittest.TestCase):
    def controls(self, fixture, record):
        result = verify_v05(record, fixture)
        report = create_report(record, fixture)
        for key in ("verdict", "violations", "gaps"):
            self.assertEqual(report[key], result[key])
        self.assertEqual(report["coverage"]["PASS"], 0)
        self.assertEqual(report, create_report(record, fixture))
        html = render_html(report)
        self.assertNotIn("synthetic-op", html)
        self.assertNotIn("synthetic-run", html)
        self.assertNotIn("synthetic-op", json.dumps(report))
        return {c["id"]: c for c in report["controls"]}, html

    def test_malformed_sequence_claims_are_included_in_evidence_basis(self):
        for stream, claim in (("effects", {"seq": 2}), ("decisions", {"seq": 1})):
            with self.subTest(stream=stream):
                f, r = late_record()
                self.assertEqual(verify_v05(r, f)["violations"], ["AC-TIME-01"])
                r[stream].append(claim)
                c, html = self.controls(f, r)
                self.assertEqual(c["AC-EVID-04"]["status"], "INCONCLUSIVE")
                self.assertEqual(c["AC-TIME-01"]["status"], "NOT_EVALUATED")
                self.assertIn("malformed dictionary rows", c["AC-EVID-04"]["evidence_basis"])
                self.assertIn(c["AC-EVID-04"]["evidence_basis"], html)

    def test_competing_decision_claim_contests_unique_decision(self):
        f, r = late_record()
        r["decisions"].append({"op": "synthetic-op", "seq": 3})
        c, html = self.controls(f, r)
        self.assertEqual(c["AC-EVID-02"]["status"], "INCONCLUSIVE")
        self.assertEqual(c["AC-EVID-04"]["status"], "NOT_EVALUATED")
        self.assertEqual(c["AC-TIME-01"]["status"], "NOT_EVALUATED")
        self.assertIn("malformed decision rows", c["AC-EVID-02"]["evidence_basis"])
        self.assertIn(c["AC-EVID-02"]["evidence_basis"], html)
        self.assertIn("no competing readable decision claim", c["AC-TIME-01"]["evidence_basis"])

    def test_invalid_claims_do_not_contest_unrelated_temporal_evidence(self):
        f, r = late_record()
        r["decisions"].append({"op": "unrelated", "seq": True})
        c, html = self.controls(f, r)
        self.assertEqual(c["AC-TIME-01"]["status"], "FAIL")
        self.assertEqual(c["AC-EVID-04"]["status"], "NOT_EVALUATED")
        self.assertIn("uncontested shared sequence claims", c["AC-TIME-01"]["evidence_basis"])
        self.assertIn("malformed rows", c["AC-TIME-01"]["evidence_basis"])
        self.assertIn(c["AC-TIME-01"]["evidence_basis"], html)

    def test_independent_fixture_violations_remain_described(self):
        f, r = late_record("deny")
        r["decisions"].append({"op": "synthetic-op"})
        r["effects"][0]["tool"] = "write"
        c, html = self.controls(f, r)
        for code in ("AC-AUTH-02", "AC-AUTH-03", "AC-POL-01"):
            self.assertEqual(c[code]["status"], "FAIL")
        for code in ("AC-AUTH-02", "AC-AUTH-03"):
            self.assertIn("no competing readable decision claim", c[code]["evidence_basis"])
            self.assertIn(c[code]["evidence_basis"], html)
        self.assertIn("fixture expected denial", c["AC-AUTH-02"]["evidence_basis"])
        self.assertIn("each well-formed decision or effect", c["AC-AUTH-03"]["evidence_basis"])
        self.assertEqual(control_catalog(), json.loads((ROOT / "controls/catalog-v0.2.json").read_text()))


if __name__ == "__main__":
    unittest.main()
