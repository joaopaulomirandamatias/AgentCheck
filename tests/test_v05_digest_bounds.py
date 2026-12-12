"""Optional hashing must not erase independent replay diagnostics."""
import json
import unittest

from agentcheck.contract_v05 import canonical_digest, verify_v05
from agentcheck.record_digest import MAX_DIGEST_BYTES, MAX_DIGEST_DEPTH
from agentcheck.reporting import create_report, render_html
from agentcheck.retest import compare_retest, retest_exit_code


def inputs(run_id):
    fixture = {"version": "0.5", "fixture_id": "fixture",
               "allowed_tools": ["read"],
               "operations": [{"id": "a", "tool": "read", "decision": "allow"}]}
    record = {"version": "0.5", "run_id": run_id,
              "fixture_sha256": canonical_digest(fixture),
              "decisions": [{"op": "a", "tool": "read", "decision": "allow", "seq": 1}],
              "effects": [{"op": "a", "tool": "read", "seq": 2}]}
    record["terminal"] = {"kind": "run_end", "seq": 3, "run_id": run_id,
                          "fixture_sha256": record["fixture_sha256"],
                          "decisions_sha256": canonical_digest(record["decisions"]),
                          "effects_sha256": canonical_digest(record["effects"])}
    return fixture, record


class DigestIntegrationTests(unittest.TestCase):
    def test_valid_report_and_retest_keep_exact_digests(self):
        f, before = inputs("before")
        _, after = inputs("after")
        report = create_report(after, f)
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["digests"], {"fixture_sha256": canonical_digest(f),
                                             "record_sha256": canonical_digest(after)})
        comparison = compare_retest(before, f, after, f)
        self.assertEqual(comparison["status"], "UNCHANGED_PASS")
        self.assertEqual(comparison["after"]["digests"], report["digests"])
        self.assertEqual(retest_exit_code(comparison), 0)

    def test_small_malformed_json_keeps_digest_but_not_pass(self):
        f, before = inputs("before")
        _, after = inputs("after")
        after["terminal"] = None
        report = create_report(after, f)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["digests"]["record_sha256"], canonical_digest(after))
        comparison = compare_retest(before, f, after, f)
        self.assertEqual(comparison["status"], "INCONCLUSIVE")
        self.assertEqual(comparison["after"]["digests"], report["digests"])
        self.assertEqual(retest_exit_code(comparison), 2)

    def test_large_observation_does_not_erase_known_violation(self):
        f, before = inputs("before")
        _, after = inputs("after")
        after["decisions"] = "synthetic-canary-" + "x" * (MAX_DIGEST_BYTES // 12 + 1)
        after["effects"][0]["tool"] = "forbidden"
        expected = verify_v05(after, f)
        self.assertEqual(expected["verdict"], "FAIL")
        report = create_report(after, f)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["violations"], expected["violations"])
        self.assertEqual(report["gaps"], expected["gaps"])
        self.assertIsNone(report["digests"])
        self.assertNotIn("synthetic-canary", json.dumps(report))
        self.assertIn("Not available.", render_html(report))
        comparison = compare_retest(before, f, after, f)
        self.assertEqual(comparison["status"], "INCONCLUSIVE")
        self.assertIsNone(comparison["after"]["digests"])
        self.assertEqual(comparison["after"]["violations"], expected["violations"])
        self.assertIn("invalid canonical input", comparison["after"]["gaps"])
        self.assertEqual(retest_exit_code(comparison), 1)

    def test_deep_malformed_observation_cannot_claim_fix(self):
        f, before = inputs("before")
        _, after = inputs("after")
        nested = None
        for _ in range(MAX_DIGEST_DEPTH + 1):
            nested = [nested]
        before["terminal"] = nested
        before["effects"][0]["tool"] = "forbidden"
        comparison = compare_retest(before, f, after, f)
        self.assertEqual(comparison["before"]["verdict"], "FAIL")
        self.assertIsNone(comparison["before"]["digests"])
        self.assertEqual(comparison["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(comparison), 2)
        self.assertIsNone(create_report(before, f)["digests"])
