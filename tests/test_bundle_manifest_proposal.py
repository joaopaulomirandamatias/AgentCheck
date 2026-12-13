"""Shape-only review tests; no runtime bundle implementation or approval."""
import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "docs/architecture/evidence-bundle-v01-manifest-proposal.schema.json"


def sample(profile="report"):
    def artifact():
        return {"sha256": "a" * 64, "size_bytes": 32}
    manifest = {
        "bundle_version": "0.1", "profile": profile,
        "generator_version": "0.1.0a3", "source_contract": "0.5",
        "contents_are": "derived-report-only", "authenticity": "not-established",
        "replayability": "external-inputs-required",
        "artifacts": {"report.json": artifact(), "report.html": artifact()},
    }
    if profile == "retest":
        manifest["artifacts"]["retest.json"] = artifact()
    return manifest


class CandidateManifestShapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)

    def reject(self, value):
        self.assertFalse(self.validator.is_valid(value))

    def test_both_profiles(self):
        for profile in ("report", "retest"):
            self.validator.validate(sample(profile))

    def test_profile_inventory(self):
        x = sample("report")
        x["artifacts"]["retest.json"] = copy.deepcopy(x["artifacts"]["report.json"])
        self.reject(x)
        x = sample("retest")
        del x["artifacts"]["retest.json"]
        self.reject(x)
        x = sample()
        del x["artifacts"]["report.html"]
        self.reject(x)

    def test_unknown_paths_and_fields(self):
        for path in ("../report.json", "raw.json", "sub/report.json", "manifest.json"):
            x = sample()
            x["artifacts"][path] = copy.deepcopy(x["artifacts"]["report.json"])
            self.reject(x)
        x = sample()
        x["source_path"] = "/private/synthetic"
        self.reject(x)
        x = sample()
        x["artifacts"]["report.json"]["path"] = "../report.json"
        self.reject(x)

    def test_digest_shape(self):
        for digest in ("A" * 64, "a" * 63, "a" * 65, "a" * 64 + "\n", "z" * 64):
            x = sample()
            x["artifacts"]["report.json"]["sha256"] = digest
            self.reject(x)

    def test_size_bounds(self):
        for path, cap in (("report.json", 1048576), ("report.html", 2097152), ("retest.json", 1048576)):
            x = sample("retest")
            x["artifacts"][path]["size_bytes"] = cap
            self.validator.validate(x)
            for bad in (0, -1, cap + 1, True, 1.5, "32"):
                x["artifacts"][path]["size_bytes"] = bad
                self.reject(x)

    def test_no_authenticity_or_replay_claims(self):
        for key, value in (("authenticity", "verified"), ("replayability", "reproducible"),
                           ("contents_are", "raw-evidence"), ("verdict", "PASS")):
            x = sample()
            x[key] = value
            self.reject(x)

    def test_version_and_generator_bounds(self):
        for key, value in (("bundle_version", "0.2"), ("source_contract", "0.6"),
                           ("profile", "other"), ("generator_version", "../0.1"),
                           ("generator_version", "1.0\n"), ("generator_version", "1" * 33)):
            x = sample()
            x[key] = value
            self.reject(x)

    def test_required_keys(self):
        for key in sample():
            x = sample()
            del x[key]
            self.reject(x)

    def test_digest_boundaries_all_artifacts(self):
        suffixes = ("\n", "\r", "\r\n", "\t", " ", "\x00", "\u0085", "\u2028", "\u2029")
        for profile in ("report", "retest"):
            for path in sample(profile)["artifacts"]:
                for digest in ("0123456789abcdef" * 4, "0" * 64, "f" * 64):
                    x = sample(profile)
                    x["artifacts"][path]["sha256"] = digest
                    with self.subTest(profile=profile, path=path, digest=digest):
                        self.validator.validate(x)
                for suffix in suffixes:
                    for digest in ("a" * 64 + suffix, "a" * 63 + suffix, suffix + "a" * 64):
                        x = sample(profile)
                        x["artifacts"][path]["sha256"] = digest
                        with self.subTest(profile=profile, path=path, digest=repr(digest)):
                            self.reject(x)

    def test_generator_full_boundaries(self):
        for version in ("0", "1" * 32, "1.2.3-rc+local"):
            x = sample()
            x["generator_version"] = version
            self.validator.validate(x)
        for bad in ("", "1" * 33, "a1", "1\n", "1\r", "1\r\n", "1\t", "1 ",
                    "1\x00", "1\u0085", "1\u2028", "1\u2029", "１.0", "1/2", "1_2"):
            x = sample()
            x["generator_version"] = bad
            with self.subTest(version=repr(bad)):
                self.reject(x)

    def test_scalar_patterns_have_absolute_boundary(self):
        # Defense in depth: the pattern alone should reject a terminal LF,
        # even without the separate length or disallowed-character guards.
        props = self.validator.schema["properties"]
        fields = [(props["generator_version"], "1.0")]
        for artifact in props["artifacts"]["properties"].values():
            fields.append((artifact["properties"]["sha256"], "a" * 64))
        for field, valid in fields:
            pattern_only = Draft202012Validator({"type": "string", "pattern": field["pattern"]})
            self.assertTrue(pattern_only.is_valid(valid))
            for suffix in ("\n", "\r", "\r\n", "\u2028", "\u2029"):
                with self.subTest(pattern=field["pattern"], suffix=repr(suffix)):
                    self.assertFalse(pattern_only.is_valid(valid + suffix))

    def test_shape_does_not_establish_runtime_validity(self):
        # JSON Schema's mathematical integer admits integral floats. Raw byte
        # lengths, aggregate package size and stored hashes need runtime checks.
        x = sample("retest")
        x["artifacts"]["report.json"]["size_bytes"] = 32.0
        self.validator.validate(x)
        for path, cap in (("report.json", 1048576), ("report.html", 2097152), ("retest.json", 1048576)):
            x["artifacts"][path]["size_bytes"] = cap
        self.validator.validate(x)
        self.assertEqual(sum(a["size_bytes"] for a in x["artifacts"].values()), 4194304)


if __name__ == "__main__":
    unittest.main()
