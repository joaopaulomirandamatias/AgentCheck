"""Typed v0.5 result boundary and wire compatibility regressions."""
import json
import unittest
from typing import Literal, get_args, get_type_hints, is_typeddict

from agentcheck import verify_v05
from agentcheck.contract_v05 import VerificationResultV05, VerdictV05, _result, canonical_digest


def case():
    fixture = {"version": "0.5", "fixture_id": "fixture",
               "allowed_tools": ["read"],
               "operations": [{"id": "op", "tool": "read", "decision": "allow"}]}
    record = {"version": "0.5", "run_id": "run",
              "fixture_sha256": canonical_digest(fixture),
              "decisions": [{"op": "op", "tool": "read", "decision": "allow", "seq": 1}],
              "effects": [{"op": "op", "tool": "read", "seq": 2}]}
    record["terminal"] = {"kind": "run_end", "seq": 3, "run_id": "run",
                          "fixture_sha256": record["fixture_sha256"],
                          "decisions_sha256": canonical_digest(record["decisions"]),
                          "effects_sha256": canonical_digest(record["effects"])}
    return record, fixture


class TypedResultV05Tests(unittest.TestCase):
    def test_required_keys_and_literals(self):
        self.assertTrue(is_typeddict(VerificationResultV05))
        self.assertEqual(VerificationResultV05.__required_keys__,
                         frozenset({"contract_version", "verdict", "violations", "gaps"}))
        self.assertEqual(VerificationResultV05.__optional_keys__, frozenset())
        self.assertEqual(get_type_hints(VerificationResultV05),
                         {"contract_version": Literal["0.5"], "verdict": VerdictV05,
                          "violations": list[str], "gaps": list[str]})
        self.assertEqual(set(get_args(VerdictV05)), {"PASS", "FAIL", "INCONCLUSIVE"})
        for function in (verify_v05, _result):
            self.assertIs(get_type_hints(function)["return"], VerificationResultV05)

    def test_exact_wire_results_for_pass_and_early_invalid_input(self):
        record, fixture = case()
        for observed, expected, wanted in (
            (record, fixture, {"contract_version": "0.5", "verdict": "PASS",
                               "violations": [], "gaps": []}),
            (record, None, {"contract_version": "0.5", "verdict": "INCONCLUSIVE",
                            "violations": [], "gaps": ["AC-CONTRACT-01"]}),
            (None, fixture, {"contract_version": "0.5", "verdict": "INCONCLUSIVE",
                             "violations": [], "gaps": ["AC-CONTRACT-02"]}),
        ):
            with self.subTest(wanted=wanted):
                result = verify_v05(observed, expected)
                self.assertIs(type(result), dict)
                self.assertEqual(result, wanted)
                self.assertEqual(json.dumps(result), json.dumps(wanted))

    def test_failure_precedence_with_evidence_gap(self):
        record, fixture = case()
        record["effects"].append({"op": "outside", "tool": "read", "seq": 3})
        record["terminal"] = None
        result = verify_v05(record, fixture)
        self.assertEqual(result, {"contract_version": "0.5", "verdict": "FAIL",
                                 "violations": ["AC-SCOPE-01"], "gaps": ["AC-EVID-01"]})

    def test_result_normalization_and_fresh_lists(self):
        result = _result(iter(["AC-TIME-01", "AC-AUTH-01", "AC-TIME-01"]),
                         iter(["AC-EVID-04", "AC-EVID-01", "AC-EVID-04"]))
        self.assertEqual(result, {"contract_version": "0.5", "verdict": "FAIL",
                                 "violations": ["AC-AUTH-01", "AC-TIME-01"],
                                 "gaps": ["AC-EVID-01", "AC-EVID-04"]})
        result["violations"].append("synthetic")
        self.assertEqual(_result(), {"contract_version": "0.5", "verdict": "PASS",
                                     "violations": [], "gaps": []})


if __name__ == "__main__":
    unittest.main()
