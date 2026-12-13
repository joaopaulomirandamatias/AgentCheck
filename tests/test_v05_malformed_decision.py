"""Readable malformed decision claims contest operation uniqueness only."""
import unittest

from agentcheck.contract_v05 import canonical_digest, verify_v05


def late_record():
    fixture = {
        "version": "0.5", "fixture_id": "f1", "allowed_tools": ["read"],
        "operations": [{"id": "a", "tool": "read", "decision": "allow"},
                       {"id": "b", "tool": "write", "decision": "deny"}],
    }
    record = {
        "version": "0.5", "run_id": "r1", "fixture_sha256": canonical_digest(fixture),
        "decisions": [{"op": "a", "tool": "read", "decision": "allow", "seq": 3},
                      {"op": "b", "tool": "write", "decision": "deny", "seq": 2}],
        "effects": [{"op": "a", "tool": "read", "seq": 1}], "terminal": None,
    }
    return fixture, record


class MalformedDecisionTests(unittest.TestCase):
    def test_competing_malformed_decision_at_distinct_sequence(self):
        f, r = late_record()
        self.assertEqual(verify_v05(r, f)["violations"], ["AC-TIME-01"])
        r["decisions"].append({"op": "a", "seq": 4, "decision": "allow"})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01", "AC-EVID-02"])
        r["decisions"].reverse()
        self.assertEqual(verify_v05(r, f), result)

    def test_claim_without_readable_sequence(self):
        f, r = late_record()
        r["decisions"].append({"op": "a", "seq": True})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertIn("AC-EVID-02", result["gaps"])
        self.assertNotIn("AC-EVID-04", result["gaps"])

    def test_unrelated_claims_do_not_suppress_temporal_violation(self):
        for claim in ({"op": "b"}, {"op": "outside"}, {"op": ["a"]}, {"op": "a "}, {}):
            with self.subTest(claim=claim):
                f, r = late_record()
                r["decisions"].append(claim)
                self.assertEqual(verify_v05(r, f)["violations"], ["AC-TIME-01"])
        f, r = late_record()
        r["effects"].append({"op": "a", "seq": 4})
        self.assertEqual(verify_v05(r, f)["violations"], ["AC-TIME-01"])

    def test_independent_policy_and_effect_violations_survive(self):
        f, r = late_record()
        r["decisions"][0]["decision"] = "deny"
        r["decisions"].append({"op": "a", "seq": 4})
        r["effects"].append({"op": "b", "tool": "write", "seq": 5})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-01", "AC-AUTH-02", "AC-POL-01"])
        self.assertIn("AC-EVID-02", result["gaps"])
        r["effects"].pop()
        self.assertEqual(verify_v05(r, f)["violations"], ["AC-POL-01"])

    def test_malformed_claim_never_supplies_decision_or_policy_violation(self):
        f, r = late_record()
        r["decisions"][0] = {"op": "a", "decision": "deny", "seq": 3}
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertIn("AC-EVID-02", result["gaps"])

    def test_contested_operation_does_not_hide_other_temporal_violation(self):
        f, r = late_record()
        f["operations"].append({"id": "c", "tool": "read", "decision": "allow"})
        r["fixture_sha256"] = canonical_digest(f)
        r["decisions"].extend([{"op": "a"}, {"op": "c", "tool": "read", "decision": "allow", "seq": 6}])
        r["effects"].append({"op": "c", "tool": "read", "seq": 5})
        result = verify_v05(r, f)
        self.assertEqual(result["violations"], ["AC-TIME-01"])
        self.assertIn("AC-EVID-02", result["gaps"])


if __name__ == "__main__":
    unittest.main()
