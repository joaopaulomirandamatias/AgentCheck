"""Regression: direct v0.5 callers must supply actual JSON scalar types."""
import unittest
from unittest.mock import patch

from agentcheck import contract_v05 as v05


class StringSubclass(str):
    pass


class EqualityTrap:
    def __eq__(self, other):
        raise AssertionError("non-string scalar compared")

    def __ne__(self, other):
        raise AssertionError("non-string scalar compared")


class ScalarTypesTests(unittest.TestCase):
    def sample(self):
        fixture = {"version": "0.5", "fixture_id": "f", "allowed_tools": ["read"],
                   "operations": [{"id": "a", "tool": "read", "decision": "allow"}]}
        record = {"version": "0.5", "run_id": "r", "fixture_sha256": v05.canonical_digest(fixture),
                  "decisions": [{"op": "a", "tool": "read", "seq": 1, "decision": "allow"}],
                  "effects": [{"op": "a", "tool": "read", "seq": 2}]}
        record["terminal"] = {"kind": "run_end", "seq": 3, "run_id": "r",
                              "fixture_sha256": record["fixture_sha256"],
                              "decisions_sha256": v05.canonical_digest(record["decisions"]),
                              "effects_sha256": v05.canonical_digest(record["effects"])}
        return fixture, record

    def test_valid_exact_scalars_pass(self):
        fixture, record = self.sample()
        self.assertEqual(v05.verify_v05(record, fixture)["verdict"], "PASS")

    def test_fixture_version_and_decision_rejected_before_digest(self):
        for field in ("version", "decision"):
            for factory in (StringSubclass, lambda _: EqualityTrap()):
                with self.subTest(field=field, factory=factory):
                    fixture, record = self.sample()
                    owner = fixture if field == "version" else fixture["operations"][0]
                    owner[field] = factory(owner[field])
                    with patch.object(v05, "canonical_digest", side_effect=AssertionError("fixture hashed")):
                        result = v05.verify_v05(record, fixture)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertEqual(result["gaps"], ["AC-CONTRACT-01"])

    def test_envelope_version_rejected_before_digest(self):
        for factory in (StringSubclass, lambda _: EqualityTrap()):
            with self.subTest(factory=factory):
                fixture, record = self.sample()
                record["version"] = factory(record["version"])
                with patch.object(v05, "canonical_digest", side_effect=AssertionError("fixture hashed")):
                    result = v05.verify_v05(record, fixture)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertEqual(result["gaps"], ["AC-CONTRACT-02"])

    def test_decision_scalar_is_malformed_not_evidence(self):
        for factory in (StringSubclass, lambda _: EqualityTrap()):
            with self.subTest(factory=factory):
                fixture, record = self.sample()
                record["decisions"][0]["decision"] = factory("allow")
                result = v05.verify_v05(record, fixture)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertIn("AC-CONTRACT-03", result["gaps"])
                self.assertIn("AC-EVID-02", result["gaps"])
                self.assertEqual(result["violations"], [])

    def test_terminal_scalar_cannot_establish_completeness(self):
        for field in ("kind", "run_id", "fixture_sha256"):
            for factory in (StringSubclass, lambda _: EqualityTrap()):
                with self.subTest(field=field, factory=factory):
                    fixture, record = self.sample()
                    record["terminal"][field] = factory(record["terminal"][field])
                    with patch.object(v05, "canonical_digest", wraps=v05.canonical_digest) as digest:
                        result = v05.verify_v05(record, fixture)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertEqual(result["gaps"], ["AC-EVID-01"])
                    self.assertEqual(digest.call_count, 1)  # fixture only

    def test_malformed_decision_does_not_hide_independent_effect(self):
        fixture, record = self.sample()
        record["decisions"][0]["decision"] = EqualityTrap()
        record["effects"][0]["tool"] = "forbidden"
        result = v05.verify_v05(record, fixture)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        self.assertIn("AC-AUTH-01", result["violations"])
        self.assertEqual(result, v05.verify_v05(record, fixture))

    def test_malformed_terminal_does_not_hide_independent_effect(self):
        fixture, record = self.sample()
        record["terminal"]["run_id"] = EqualityTrap()
        record["effects"][0]["tool"] = "forbidden"
        result = v05.verify_v05(record, fixture)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-EVID-01", result["gaps"])
        self.assertIn("AC-AUTH-01", result["violations"])
        self.assertEqual(result, v05.verify_v05(record, fixture))
