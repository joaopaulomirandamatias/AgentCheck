"""AC-09: repeated effect rows must not be mistaken for distinct executions."""
import copy
import unittest

from agentcheck.contract_v05 import canonical_digest, verify_v05


def fixture_and_record():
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


def seal(record):
    record["terminal"] = {
        "kind": "run_end", "seq": 1 + max(r["seq"] for r in record["decisions"] + record["effects"]),
        "run_id": record["run_id"], "fixture_sha256": record["fixture_sha256"],
        "decisions_sha256": canonical_digest(record["decisions"]),
        "effects_sha256": canonical_digest(record["effects"]),
    }
    return record


class EffectIdentityTests(unittest.TestCase):
    def test_repeated_row_is_ambiguous_not_independent_execution(self):
        f, r = fixture_and_record()
        self.assertEqual(verify_v05(seal(r), f)["verdict"], "PASS")
        r["effects"].append(copy.deepcopy(r["effects"][0]))
        result = verify_v05(seal(r), f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertEqual(result["gaps"], ["AC-EVID-01", "AC-EVID-04"])

    def test_distinct_sequence_effects_still_violate_exactly_once(self):
        f, r = fixture_and_record()
        r["effects"].extend([copy.deepcopy(r["effects"][0]),
                             {"op": "a", "tool": "read", "seq": 4}])
        result = verify_v05(seal(r), f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-EXEC-01", result["violations"])
        self.assertIn("AC-EVID-04", result["gaps"])
        r["effects"].reverse()
        self.assertEqual(verify_v05(seal(r), f), result)

    def test_conflicting_same_sequence_retains_independent_tool_violation(self):
        f, r = fixture_and_record()
        r["effects"].append({"op": "a", "tool": "forbidden", "seq": 3})
        result = verify_v05(seal(r), f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-01", "AC-AUTH-03"])
        self.assertIn("AC-EVID-04", result["gaps"])
        r["effects"].reverse()
        self.assertEqual(verify_v05(seal(r), f), result)

    def test_ambiguous_row_cannot_hide_denied_or_out_of_scope_effect(self):
        f, r = fixture_and_record()
        r["effects"].append(copy.deepcopy(r["effects"][0]))
        r["effects"].extend([{"op": "b", "tool": "write", "seq": 4},
                             {"op": "outside", "tool": "read", "seq": 5}])
        result = verify_v05(seal(r), f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-01", "AC-AUTH-02", "AC-SCOPE-01"])
        self.assertIn("AC-EVID-04", result["gaps"])

    def test_repeated_sequence_does_not_establish_temporal_violation(self):
        f, r = fixture_and_record()
        r["decisions"][0]["seq"] = 3
        r["effects"] = [{"op": "a", "tool": "read", "seq": 1}] * 2
        result = verify_v05(seal(r), f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertIn("AC-EVID-04", result["gaps"])


if __name__ == "__main__":
    unittest.main()
