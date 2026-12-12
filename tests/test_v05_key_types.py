"""Exact JSON object keys and bounded recovery of malformed claims."""
import unittest
from unittest.mock import patch

from agentcheck import contract_v05 as v05


class StringSubclass(str):
    pass


class CollisionKey:
    def __init__(self, field):
        self.field = field

    def __hash__(self):
        return hash(self.field)

    def __eq__(self, other):
        raise AssertionError("foreign key compared")


def sample():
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


def replace_key(mapping, field, factory):
    value = mapping.pop(field)
    mapping[factory(field)] = value


class KeyTypesTests(unittest.TestCase):
    def test_valid_keys_pass(self):
        f, r = sample()
        self.assertEqual(v05.verify_v05(r, f)["verdict"], "PASS")

    def test_fixture_and_operation_keys_rejected_before_digest(self):
        for target, field in (("fixture", "version"), ("op", "id")):
            for factory in (StringSubclass, CollisionKey):
                with self.subTest(target=target, factory=factory):
                    f, r = sample()
                    replace_key(f if target == "fixture" else f["operations"][0], field, factory)
                    with patch.object(v05, "canonical_digest", side_effect=AssertionError("hashed")):
                        self.assertEqual(v05.verify_v05(r, f)["gaps"], ["AC-CONTRACT-01"])

    def test_envelope_keys_rejected_before_digest(self):
        for factory in (StringSubclass, CollisionKey):
            with self.subTest(factory=factory):
                f, r = sample()
                replace_key(r, "version", factory)
                with patch.object(v05, "canonical_digest", side_effect=AssertionError("hashed")):
                    self.assertEqual(v05.verify_v05(r, f)["gaps"], ["AC-CONTRACT-02"])

    def test_terminal_foreign_key_cannot_establish_completeness(self):
        for factory in (StringSubclass, CollisionKey):
            with self.subTest(factory=factory):
                f, r = sample()
                replace_key(r["terminal"], "kind", factory)
                result = v05.verify_v05(r, f)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertEqual(result["gaps"], ["AC-EVID-01"])

    def test_foreign_row_keys_do_not_supply_evidence(self):
        for stream in ("decisions", "effects"):
            for factory in (StringSubclass, CollisionKey):
                with self.subTest(stream=stream, factory=factory):
                    f, r = sample()
                    replace_key(r[stream][0], "tool", factory)
                    result = v05.verify_v05(r, f)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertIn("AC-CONTRACT-03", result["gaps"])
                    self.assertEqual(result["violations"], [])

    def test_actual_keys_retain_claims_without_comparing_foreign_keys(self):
        f, r = sample()
        r["decisions"].append({"op": "a", "seq": 2, CollisionKey("tool"): "read"})
        result = v05.verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertTrue({"AC-CONTRACT-03", "AC-EVID-02", "AC-EVID-04"} <= set(result["gaps"]))
        r["effects"][0]["tool"] = "forbidden"
        self.assertIn("AC-AUTH-01", v05.verify_v05(r, f)["violations"])

    def test_spoofed_claim_keys_are_not_readable_claims(self):
        for factory in (StringSubclass, CollisionKey):
            with self.subTest(factory=factory):
                f, r = sample()
                r["decisions"].append({factory("op"): "a", factory("seq"): 2})
                result = v05.verify_v05(r, f)
                self.assertEqual(result["verdict"], "INCONCLUSIVE")
                self.assertNotIn("AC-EVID-02", result["gaps"])
                self.assertNotIn("AC-EVID-04", result["gaps"])

    def test_oversized_claim_scan_is_opaque_and_order_independent(self):
        f, r = sample()
        r["decisions"][0]["seq"] = 3
        r["effects"][0]["seq"] = 1
        row = {"op": "a", "seq": 3, **{f"extra_{i}": None for i in range(16384)}}
        r["decisions"].append(row)
        result = v05.verify_v05(r, f)
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["violations"], [])
        self.assertNotIn("AC-EVID-04", result["gaps"])
        self.assertEqual(result, v05.verify_v05({**r, "decisions": [r["decisions"][0], dict(reversed(list(row.items())))]}, f))
        r["effects"][0]["tool"] = "forbidden"
        self.assertIn("AC-AUTH-01", v05.verify_v05(r, f)["violations"])
