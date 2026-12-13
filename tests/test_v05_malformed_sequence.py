"""Malformed rows may contest a sequence without establishing an event."""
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


class MalformedSequenceTests(unittest.TestCase):
    def test_malformed_effect_contests_decision_sequence(self):
        f, r = late_record()
        self.assertEqual(verify_v05(r, f)["violations"], ["AC-TIME-01"])
        r["effects"].append({"seq": 3, "op": "a"})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01", "AC-EVID-04"])

    def test_malformed_decision_contests_effect_sequence(self):
        f, r = late_record()
        r["decisions"].append({"seq": 1, "op": "b", "tool": "write", "decision": "unknown"})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertIn("AC-EVID-04", result["gaps"])
        r["decisions"].reverse()
        self.assertEqual(verify_v05(r, f), result)

    def test_unrelated_malformed_sequence_retains_temporal_violation(self):
        f, r = late_record()
        r["effects"].append({"seq": 4, "op": "a"})
        result = verify_v05(r, f)
        self.assertEqual(result["violations"], ["AC-TIME-01"])
        self.assertNotIn("AC-EVID-04", result["gaps"])

    def test_contested_sequence_preserves_independent_violations(self):
        f, r = late_record()
        r["effects"].extend([{"seq": 1}, {"seq": 4, "op": "b", "tool": "write"},
                             {"seq": 5, "op": "outside", "tool": "read"}])
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-01", "AC-AUTH-02", "AC-SCOPE-01"])
        self.assertIn("AC-EVID-04", result["gaps"])
        r["effects"].reverse()
        self.assertEqual(verify_v05(r, f), result)

    def test_invalid_sequence_types_do_not_contest_integer_sequence(self):
        for value in (True, 1.0, "1", 0, 514, None):
            with self.subTest(value=value):
                f, r = late_record()
                r["effects"].append({"seq": value})
                result = verify_v05(r, f)
                self.assertEqual(result["violations"], ["AC-TIME-01"])
                self.assertNotIn("AC-EVID-04", result["gaps"])

    def test_malformed_claim_never_counts_as_effect_or_decision(self):
        f, r = late_record()
        r["effects"] = [{"seq": 3, "op": "b"}]
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertIn("AC-EVID-03", result["gaps"])
        self.assertIn("AC-EVID-04", result["gaps"])


if __name__ == "__main__":
    unittest.main()
