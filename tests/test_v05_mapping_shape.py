"""Reject wrong-sized mappings before copying their key sets."""
import copy
import unittest
from unittest.mock import patch

from agentcheck import contract_v05 as verifier


def sample():
    fixture = {"version": "0.5", "fixture_id": "fixture", "allowed_tools": ["read"],
               "operations": [{"id": "op", "tool": "read", "decision": "allow"}]}
    decisions = [{"op": "op", "tool": "read", "seq": 1, "decision": "allow"}]
    effects = [{"op": "op", "tool": "read", "seq": 2}]
    digest = verifier.canonical_digest(fixture)
    record = {"version": "0.5", "run_id": "run", "fixture_sha256": digest,
              "decisions": decisions, "effects": effects,
              "terminal": {"kind": "run_end", "seq": 3, "run_id": "run",
                           "fixture_sha256": digest,
                           "decisions_sha256": verifier.canonical_digest(decisions),
                           "effects_sha256": verifier.canonical_digest(effects)}}
    return fixture, record


def enlarge(mapping):
    mapping.update({f"extra_{i}": None for i in range(8192)})
    return mapping


class MappingShapeTests(unittest.TestCase):
    def verify_without_large_copy(self, fixture, record):
        # Structural spy rather than timing/memory thresholds: no call may
        # construct a set from an oversized mapping during verification.
        with patch.object(verifier, "set", wraps=set, create=True) as spy:
            result = verifier.verify_v05(record, fixture)
        self.assertFalse(any(call.args and type(call.args[0]) is dict and
                             len(call.args[0]) > 6 for call in spy.call_args_list))
        return result

    def test_oversized_fixture_and_operation(self):
        for target in ("fixture", "operation"):
            with self.subTest(target=target):
                fixture, record = sample()
                enlarge(fixture if target == "fixture" else fixture["operations"][0])
                result = self.verify_without_large_copy(fixture, record)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertEqual(result["gaps"], ["AC-CONTRACT-01"])

    def test_oversized_envelope(self):
        fixture, record = sample()
        result = self.verify_without_large_copy(fixture, enlarge(record))
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["gaps"], ["AC-CONTRACT-02"])

    def test_oversized_competing_decision_retains_ambiguity(self):
        fixture, record = sample()
        record["decisions"].append(enlarge(copy.deepcopy(record["decisions"][0])))
        result = self.verify_without_large_copy(fixture, record)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertTrue({"AC-CONTRACT-03", "AC-EVID-01", "AC-EVID-02", "AC-EVID-04"}
                        <= set(result["gaps"]))

    def test_oversized_effect_preserves_independent_violation(self):
        fixture, record = sample()
        record["effects"].append(enlarge({"op": "op", "tool": "read", "seq": 3}))
        record["effects"][0]["tool"] = "forbidden"
        result = self.verify_without_large_copy(fixture, record)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-AUTH-01", result["violations"])
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        self.assertNotIn("AC-EXEC-01", result["violations"])

    def test_oversized_terminal_preserves_independent_violation(self):
        fixture, record = sample()
        enlarge(record["terminal"])
        record["effects"][0]["tool"] = "forbidden"
        result = self.verify_without_large_copy(fixture, record)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-AUTH-01", result["violations"])
        self.assertIn("AC-EVID-01", result["gaps"])

    def test_equal_cardinality_does_not_bypass_exact_keys(self):
        fixture, record = sample()
        self.assertEqual(self.verify_without_large_copy(fixture, record)["verdict"], "PASS")
        row = record["decisions"][0]
        row["other"] = row.pop("decision")
        result = self.verify_without_large_copy(fixture, record)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertIn("AC-CONTRACT-03", result["gaps"])
