"""Report v0.1 shape checks; not evidence authentication or semantic validation."""
import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = ("\n", "\r", "\r\n", "\u2028", "\u2029", " ", "\t", "\x00", "x")


class ReportSchemaBoundaryTests(unittest.TestCase):
    def setUp(self):
        schema = json.loads((ROOT / "schemas/report-v0.1.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        self.validator = Draft202012Validator(schema)
        self.report = {
            "report_version": "0.1", "contract_version": "0.5", "catalog_version": "0.2",
            "verdict": "FAIL", "input_error": False, "unmapped_diagnostic": False,
            "digests": {"fixture_sha256": "a" * 64, "record_sha256": "b" * 64},
            "violations": ["AC-AUTH-01"], "gaps": ["AC-EVID-01"],
            "coverage": {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 1, "NOT_EVALUATED": 14},
            "controls": [
                {"id": f"AC-TEST-{i:02d}", "title": "Synthetic", "severity": "high",
                 "evidence_basis": "Shape only", "status": "NOT_EVALUATED", "basis": "Synthetic"}
                for i in range(16)
            ],
            "limitations": ["Synthetic shape example, not a verified report."],
        }
        self.validator.validate(self.report)

    def test_digest_fields_reject_suffixes(self):
        for field in ("fixture_sha256", "record_sha256"):
            for suffix in SUFFIXES:
                with self.subTest(field=field, suffix=repr(suffix)):
                    report = copy.deepcopy(self.report)
                    report["digests"][field] += suffix
                    self.assertFalse(self.validator.is_valid(report))

    def test_diagnostic_arrays_reject_suffixes(self):
        for field in ("violations", "gaps"):
            for suffix in SUFFIXES:
                with self.subTest(field=field, suffix=repr(suffix)):
                    report = copy.deepcopy(self.report)
                    report[field][0] += suffix
                    self.assertFalse(self.validator.is_valid(report))

    def test_control_id_rejects_suffixes(self):
        for suffix in SUFFIXES:
            with self.subTest(suffix=repr(suffix)):
                report = copy.deepcopy(self.report)
                report["controls"][0]["id"] += suffix
                self.assertFalse(self.validator.is_valid(report))

    def test_valid_shape_and_nullable_digests_remain_supported(self):
        self.validator.validate(self.report)
        report = copy.deepcopy(self.report)
        report["digests"] = None
        self.validator.validate(report)
        # The boundary is for machine identifiers, not descriptive text.
        report["controls"][0]["title"] += "\n"
        report["limitations"][0] += "\n"
        self.validator.validate(report)
