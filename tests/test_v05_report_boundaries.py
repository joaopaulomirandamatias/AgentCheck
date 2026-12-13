"""Cross-layer regressions for exact keys, opaque claims and evidence metadata."""
import json
from pathlib import Path
import unittest

from agentcheck.contract_v05 import MAX_CLAIM_KEYS
from agentcheck.reporting import create_report, render_html
from agentcheck.retest import compare_retest, retest_exit_code
from test_contract_v05 import fixture, record, seal


class ArmedKey(str):
    armed = False

    def __hash__(self):
        if self.armed:
            raise AssertionError("foreign key hashed")
        return super().__hash__()

    def __eq__(self, other):
        if self.armed:
            raise AssertionError("foreign key compared")
        return super().__eq__(other)


def replace_key(mapping, field):
    value = mapping.pop(field)
    key = ArmedKey(field)
    mapping[key] = value
    key.armed = True


def distinct_record(f):
    r = record(f)
    r["run_id"] = "r2"
    return seal(r)


class ReportBoundaryTests(unittest.TestCase):
    def test_foreign_fixture_or_envelope_keys_cannot_pass_or_hash(self):
        for target, gap in (("fixture", "AC-CONTRACT-01"),
                            ("envelope", "AC-CONTRACT-02")):
            with self.subTest(target=target):
                f = fixture()
                before = record(f)
                after = distinct_record(f)
                invalid_fixture = fixture() if target == "fixture" else f
                replace_key(invalid_fixture if target == "fixture" else after, "version")
                p = create_report(after, invalid_fixture)
                self.assertEqual(p["verdict"], "INCONCLUSIVE")
                self.assertEqual(p["gaps"], [gap])
                self.assertIsNone(p["digests"])
                self.assertEqual(p["coverage"]["PASS"], 0)
                comparison = compare_retest(before, f, after, invalid_fixture)
                self.assertEqual(comparison["status"], "INCONCLUSIVE")
                self.assertIsNone(comparison["after"]["digests"])
                self.assertEqual(retest_exit_code(comparison), 2)

    def test_foreign_nested_keys_preserve_independent_current_failure(self):
        for target in ("terminal", "decision"):
            with self.subTest(target=target):
                f = fixture()
                before = record(f)
                after = distinct_record(f)
                after["effects"].append({"op": "b", "tool": "write", "seq": 4})
                if target == "terminal":
                    replace_key(after["terminal"], "kind")
                else:
                    replace_key(after["decisions"][0], "tool")
                p = create_report(after, f)
                self.assertEqual(p["verdict"], "FAIL")
                self.assertIn("AC-AUTH-02", p["violations"])
                self.assertIsNone(p["digests"])
                self.assertEqual(p["coverage"]["PASS"], 0)
                comparison = compare_retest(before, f, after, f)
                self.assertEqual(comparison["status"], "INCONCLUSIVE")
                self.assertEqual(comparison["after"]["verdict"], "FAIL")
                self.assertIsNone(comparison["after"]["digests"])
                self.assertEqual(retest_exit_code(comparison), 1)

    def test_opaque_claims_no_temporal_coverage_or_positive_retest(self):
        f = fixture()
        before = record(f)
        after = distinct_record(f)
        after["decisions"][0]["seq"] = 3
        after["effects"][0]["seq"] = 1
        opaque = {"op": "a", "seq": 3, **{f"extra_{i}": None for i in range(MAX_CLAIM_KEYS)}}
        after["decisions"].append(opaque)
        p = create_report(after, f)
        self.assertEqual(p["verdict"], "INCONCLUSIVE")
        self.assertEqual(p["coverage"]["PASS"], 0)
        self.assertNotIn("AC-TIME-01", p["violations"])
        self.assertNotIn("AC-EVID-04", p["gaps"])
        controls = {c["id"]: c for c in p["controls"]}
        self.assertEqual(controls["AC-TIME-01"]["status"], "NOT_EVALUATED")
        self.assertIn("opaque malformed mapping", controls["AC-TIME-01"]["evidence_basis"])
        self.assertIn("claim-entry limit", controls["AC-EVID-04"]["evidence_basis"])
        self.assertIn("opaque malformed mappings cannot establish event uniqueness", render_html(p))
        after["decisions"][-1] = dict(reversed(list(opaque.items())))
        self.assertEqual(p, create_report(after, f))
        self.assertEqual(render_html(p), render_html(create_report(after, f)))
        comparison = compare_retest(before, f, after, f)
        self.assertEqual(comparison["status"], "INCONCLUSIVE")
        self.assertEqual(retest_exit_code(comparison), 2)

    def test_catalog_evidence_metadata_matches_packaged_report(self):
        root = Path(__file__).resolve().parents[1]
        source = json.loads((root / "controls/catalog-v0.2.json").read_text())
        f = fixture()
        p = create_report(record(f), f)
        self.assertEqual(p["verdict"], "PASS")
        observed = {c["id"]: c["evidence_basis"] for c in p["controls"]}
        self.assertEqual(observed, {c["id"]: c["evidence"] for c in source["controls"]})
        for code in ("AC-AUTH-02", "AC-AUTH-03", "AC-TIME-01"):
            self.assertIn("opaque malformed mapping", observed[code])
        for code in ("AC-EVID-02", "AC-EVID-03", "AC-EVID-04"):
            self.assertIn("examined bounded", observed[code])
        self.assertIn("exact native string keys", observed["AC-CONTRACT-03"])
