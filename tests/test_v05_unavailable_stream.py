"""Unavailable whole streams are not examined empty streams."""
import unittest

from agentcheck.contract_v05 import MAX_ROWS, canonical_digest, verify_v05


def inputs():
    fixture = {
        "version": "0.5", "fixture_id": "fixture", "allowed_tools": ["read"],
        "operations": [{"id": "a", "tool": "read", "decision": "allow"},
                       {"id": "b", "tool": "read", "decision": "deny"}],
    }
    record = {
        "version": "0.5", "run_id": "run", "fixture_sha256": canonical_digest(fixture),
        "decisions": [{"op": "a", "tool": "read", "decision": "allow", "seq": 1},
                      {"op": "b", "tool": "read", "decision": "deny", "seq": 3}],
        "effects": [{"op": "a", "tool": "read", "seq": 2}], "terminal": None,
    }
    return fixture, record


class UnavailableStreamTests(unittest.TestCase):
    def test_unexamined_decisions_are_not_missing_decisions(self):
        for unavailable in (None, {}, "invalid", [None] * (MAX_ROWS + 1)):
            with self.subTest(unavailable=type(unavailable)):
                f, r = inputs()
                r["decisions"] = unavailable
                result = verify_v05(r, f)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])
                self.assertEqual(result["violations"], [])

    def test_unexamined_effects_are_not_missing_effects(self):
        for unavailable in (None, {}, "invalid", [None] * (MAX_ROWS + 1)):
            with self.subTest(unavailable=type(unavailable)):
                f, r = inputs()
                r["effects"] = unavailable
                result = verify_v05(r, f)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])
                self.assertEqual(result["violations"], [])

    def test_empty_and_bounded_malformed_streams_still_report_missing_evidence(self):
        for stream, code in (("decisions", "AC-EVID-02"), ("effects", "AC-EVID-03")):
            for rows in ([], [None], [None] * MAX_ROWS):
                with self.subTest(stream=stream, count=len(rows)):
                    f, r = inputs()
                    r[stream] = rows
                    result = verify_v05(r, f)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertIn(code, result["gaps"])

    def test_oversized_decisions_preserve_independent_effect_violations(self):
        f, r = inputs()
        r["decisions"] *= MAX_ROWS
        r["effects"] += [{"op": "b", "tool": "read", "seq": 4},
                         {"op": "outside", "tool": "forbidden", "seq": 5},
                         {"op": "a", "tool": "read", "seq": 6}]
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-01", "AC-AUTH-02", "AC-EXEC-01", "AC-SCOPE-01"])
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])
        r["decisions"].reverse()
        r["effects"].reverse()
        self.assertEqual(verify_v05(r, f), result)

    def test_oversized_effects_preserve_independent_decision_violations(self):
        f, r = inputs()
        r["effects"] *= MAX_ROWS + 1
        r["decisions"][0].update(tool="other", decision="deny")
        r["decisions"].append({"op": "a", "seq": 1})
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], ["AC-AUTH-03", "AC-POL-01"])
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01", "AC-EVID-02", "AC-EVID-04"])
        r["decisions"].reverse()
        r["effects"].reverse()
        self.assertEqual(verify_v05(r, f), result)

    def test_both_unavailable_do_not_claim_absence_or_correlations(self):
        f, r = inputs()
        r["decisions"] = [None] * (MAX_ROWS + 1)
        r["effects"] = [None] * (MAX_ROWS + 1)
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["gaps"], ["AC-CONTRACT-03", "AC-EVID-01"])
        self.assertEqual(result["violations"], [])


if __name__ == "__main__":
    unittest.main()
