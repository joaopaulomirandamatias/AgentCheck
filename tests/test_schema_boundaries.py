"""AC-09 regression: schema patterns must consume the whole identifier/digest."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from agentcheck import verify_v05
from test_contract_v05 import fixture, record, seal

ROOT = Path(__file__).resolve().parents[1]


def validator(name):
    schema = json.loads((ROOT / "schemas" / (name + "-v0.5.schema.json")).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def append_to_field(obj, path, suffix):
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] += suffix


class SchemaBoundaryTests(unittest.TestCase):
    def test_fixture_identifiers_reject_trailing_line_terminators(self):
        paths = [("fixture_id",), ("allowed_tools", 0),
                 ("operations", 0, "id"), ("operations", 0, "tool")]
        for path in paths:
            for suffix in ("\n", "\r", "\r\n", "\u2028", "\u2029", "\t"):
                with self.subTest(path=path, suffix=repr(suffix)):
                    f = fixture()
                    append_to_field(f, path, suffix)
                    self.assertFalse(validator("fixture").is_valid(f))
                    result = verify_v05(record(fixture()), f)
                    self.assertEqual(result["verdict"], "INCONCLUSIVE")
                    self.assertIn("AC-CONTRACT-01", result["gaps"])

    def test_record_identifiers_reject_trailing_line_terminators(self):
        paths = [("run_id",), ("decisions", 0, "op"),
                 ("decisions", 0, "tool"), ("effects", 0, "op"),
                 ("effects", 0, "tool"), ("terminal", "run_id")]
        f = fixture()
        for path in paths:
            for suffix in ("\n", "\r", "\u2028", "\u2029"):
                with self.subTest(path=path, suffix=repr(suffix)):
                    r = record(f)
                    append_to_field(r, path, suffix)
                    self.assertFalse(validator("record").is_valid(r))
                    self.assertEqual(verify_v05(r, f)["verdict"], "INCONCLUSIVE")

    def test_record_digests_reject_trailing_line_terminators(self):
        f = fixture()
        paths = [("fixture_sha256",), ("terminal", "fixture_sha256"),
                 ("terminal", "decisions_sha256"), ("terminal", "effects_sha256")]
        for path in paths:
            for suffix in ("\n", "\r", "\u2028", "\u2029"):
                with self.subTest(path=path, suffix=repr(suffix)):
                    r = record(f)
                    append_to_field(r, path, suffix)
                    self.assertFalse(validator("record").is_valid(r))
                    self.assertEqual(verify_v05(r, f)["verdict"], "INCONCLUSIVE")

    def test_valid_ascii_identifier_length_boundaries(self):
        for identifier in ("a", "A" + "_.-9" * 15 + "abc"):
            with self.subTest(length=len(identifier)):
                f = fixture()
                f["fixture_id"] = identifier
                r = record(f)
                r["run_id"] = identifier
                seal(r)
                self.assertTrue(validator("fixture").is_valid(f))
                self.assertTrue(validator("record").is_valid(r))
                self.assertEqual(verify_v05(r, f)["verdict"], "PASS")

    def test_malformed_row_does_not_mask_independent_violation(self):
        f = fixture()
        r = record(f)
        r["decisions"][0]["op"] += "\n"
        r["effects"][0]["tool"] = "forbidden"
        seal(r)
        self.assertFalse(validator("record").is_valid(r))
        result = verify_v05(r, f)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("AC-CONTRACT-03", result["gaps"])
        self.assertIn("AC-AUTH-01", result["violations"])
