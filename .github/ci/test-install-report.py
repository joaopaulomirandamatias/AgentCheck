#!/usr/bin/env python3
"""Synthetic tests for the CI-only report validator; no network or real secrets."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.pins = self.root / "pins.txt"
        self.pins.write_text("# synthetic\nExample_Pkg==1.2\n")
        self.wheel = self.root / "agentcheck-0.1.0a3-py3-none-any.whl"
        self.wheel.write_bytes(b"synthetic wheel bytes")
        self.remote = self.item("Example-Pkg", "1.2", "https://example.invalid/example_pkg-1.2-py3-none-any.whl", "a" * 64, False)
        self.local = self.item("agentcheck", "0.1.0a3", self.wheel.as_uri(), hashlib.sha256(self.wheel.read_bytes()).hexdigest(), True)
        self.report = {"version": "1", "install": [self.remote, self.local]}

    @staticmethod
    def item(name, version, url, digest, direct):
        return {"metadata": {"name": name, "version": version}, "is_direct": direct,
                "download_info": {"url": url, "archive_info": {"hashes": {"sha256": digest}}}}

    def run_report(self, report, pins=True, wheel=True):
        return self.run_raw(json.dumps(report), pins, wheel)

    def run_raw(self, raw, pins=True, wheel=True):
        path = self.root / "report.json"
        path.write_text(raw, encoding="utf-8")
        command = [sys.executable, str(Path(__file__).with_name("check-install-report.py")), str(path)]
        if pins:
            command += ["--pins", str(self.pins)]
        if wheel:
            command += ["--wheel", str(self.wheel)]
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_valid_and_deterministic(self):
        first = self.run_report(self.report)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(len(first.stdout.splitlines()), 2)
        self.assertIn("example-pkg==1.2 " + "a" * 64, first.stdout)
        self.assertNotIn("example.invalid", first.stdout)
        self.assertEqual(first.stdout, self.run_report({"version": "1", "install": [self.local, self.remote]}).stdout)
        self.assertEqual(self.run_report({"version": "1", "install": [self.remote]}, wheel=False).returncode, 0)
        self.assertEqual(self.run_report({"version": "1", "install": [self.local]}, pins=False).returncode, 0)

    def test_rejects_missing_duplicate_unexpected_and_wrong_version(self):
        wrong = copy.deepcopy(self.remote)
        wrong["metadata"]["version"] = "9"
        extra = copy.deepcopy(self.remote)
        extra["metadata"]["name"] = "extra"
        for items in ([self.local], [self.remote, self.local, self.remote], [self.local, wrong], [self.remote, self.local, extra]):
            with self.subTest(items=len(items)):
                result = self.run_report({"version": "1", "install": items})
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")

    def test_rejects_invalid_hash_source_and_direct_dependency(self):
        for url, digest, direct in (("https://example.invalid/example_pkg-1.2-py3-none-any.whl", "x", False),
                ("http://example.invalid/example_pkg-1.2-py3-none-any.whl", "a" * 64, False),
                ("https://example.invalid/pkg.tar.gz", "a" * 64, False),
                ("https://synthetic-secret@example.invalid/example_pkg-1.2-py3-none-any.whl", "a" * 64, False),
                ("https://example.invalid/example_pkg-1.2-py3-none-any.whl", "a" * 64, True)):
            result = self.run_report({"version": "1", "install": [self.item("Example-Pkg", "1.2", url, digest, direct), self.local]})
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("synthetic-secret", result.stderr)

    def test_rejects_wheel_filename_identity_mismatch(self):
        for filename in ("other_pkg-1.2-py3-none-any.whl",
                         "example_pkg-9-py3-none-any.whl",
                         "example_pkg-1.2.whl",
                         "example_pkg-1.2-foo-py3-none-any.whl"):
            with self.subTest(filename=filename):
                item = copy.deepcopy(self.remote)
                item["download_info"]["url"] = "https://example.invalid/" + filename
                self.assertEqual(self.run_report(
                    {"version": "1", "install": [item, self.local]}).returncode, 1)
        # Correctly formed build tag and compressed platform tags are allowed.
        item = copy.deepcopy(self.remote)
        item["download_info"]["url"] = "https://example.invalid/example_pkg-1.2-1build-py3-none-manylinux2014_x86_64.manylinux_2_17_x86_64.whl"
        self.assertEqual(self.run_report(
            {"version": "1", "install": [item, self.local]}).returncode, 0)
        for filename in ("agentcheck-0.1.0a3.whl", "other-0.1.0a3-py3-none-any.whl"):
            with self.subTest(filename=filename):
                self.wheel = self.root / filename
                self.wheel.write_bytes(b"synthetic wheel bytes")
                local = copy.deepcopy(self.local)
                local["download_info"]["url"] = self.wheel.as_uri()
                self.assertEqual(self.run_report(
                    {"version": "1", "install": [self.remote, local]}).returncode, 1)

    def test_rejects_contradictory_wheel_source_kinds(self):
        for index in (0, 1):
            for field, value in (("dir_info", {"editable": True}),
                                 ("vcs_info", {"vcs": "git", "commit_id": "synthetic-secret"}),
                                 ("subdirectory", "synthetic-secret"),
                                 ("dir_info", None), ("vcs_info", None), ("subdirectory", None)):
                with self.subTest(index=index, field=field, value=value):
                    report = copy.deepcopy(self.report)
                    report["install"][index]["download_info"][field] = value
                    self.assert_rejected_without_details(json.dumps(report))

    def test_rejects_local_digest_mismatch(self):
        self.wheel.write_bytes(b"changed")
        self.assertEqual(self.run_report(self.report).returncode, 1)

    def test_rejects_bad_report_version_and_duplicate_pin(self):
        self.assertEqual(self.run_report({"version": "2", "install": [self.remote, self.local]}).returncode, 1)
        self.pins.write_text("Example_Pkg==1.2\nexample-pkg==1.2\n")
        self.assertEqual(self.run_report(self.report).returncode, 1)

    def assert_rejected_without_details(self, raw):
        result = self.run_raw(raw)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "CI install report rejected\n")

    def test_rejects_duplicate_json_members(self):
        raw = json.dumps(self.report)
        for label, old, new in (
                ("version", '"version": "1"', '"version": "2", "version": "1"'),
                ("inventory", '"install":', '"install": [], "install":'),
                ("digest", '"sha256":', '"sha256": "synthetic-secret", "sha256":'),
                ("escaped key", '"sha256":', r'"sha\u003256": "synthetic-secret", "sha256":'),
                ("unused metadata", '"metadata": {', '"metadata": {"extra": 1, "extra": 2, ')):
            with self.subTest(label=label):
                self.assertIn(old, raw)
                self.assert_rejected_without_details(raw.replace(old, new, 1))

    def test_rejects_non_json_constants(self):
        raw = json.dumps(self.report)
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant):
                self.assert_rejected_without_details(raw[:-1] + ', "unused": ' + constant + '}')


    def test_legacy_archive_hash_optional_and_consistent(self):
        baseline = self.run_report(self.report)
        self.assertEqual(baseline.returncode, 0)
        for index in (0, 1):
            for algorithm in ("sha256", "sha512"):
                with self.subTest(index=index, algorithm=algorithm):
                    report = copy.deepcopy(self.report)
                    archive = report["install"][index]["download_info"]["archive_info"]
                    if algorithm == "sha512":
                        archive["hashes"][algorithm] = "c" * 128
                    archive["hash"] = algorithm + "=" + archive["hashes"][algorithm]
                    result = self.run_report(report)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, baseline.stdout)
                    self.assertEqual(result.stderr, "")

    def test_rejects_inconsistent_or_malformed_legacy_archive_hash(self):
        for index in (0, 1):
            for legacy in ("sha256=" + "b" * 64, "sha512=" + "c" * 128,
                           "sha256=synthetic-secret", "sha256", "", None, 42,
                           {"sha256": "a" * 64}):
                with self.subTest(index=index, legacy=legacy):
                    report = copy.deepcopy(self.report)
                    archive = report["install"][index]["download_info"]["archive_info"]
                    archive["hash"] = legacy
                    self.assert_rejected_without_details(json.dumps(report))
            report = copy.deepcopy(self.report)
            archive = report["install"][index]["download_info"]["archive_info"]
            archive["hashes"]["sha512"] = "d" * 128
            archive["hash"] = "sha512=" + "c" * 128
            self.assert_rejected_without_details(json.dumps(report))

    def test_rejects_excessive_nesting_without_traceback(self):
        raw = json.dumps(self.report)
        def nested(nesting):
            return raw[:-1] + ', "unused": ' + '[' * nesting + '0' + ']' * nesting + '}'
        self.assertEqual(self.run_raw(nested(62)).returncode, 0)
        self.assert_rejected_without_details(nested(63))
        self.assert_rejected_without_details(nested(sys.getrecursionlimit() + 100))

    def test_report_byte_limit_inclusive(self):
        limit = 16 * 1024 * 1024
        raw = json.dumps(self.report, ensure_ascii=True)
        baseline = self.run_raw(raw)
        self.assertEqual(baseline.returncode, 0)
        boundary = raw + " " * (limit - len(raw))
        accepted = self.run_raw(boundary)
        self.assertEqual(accepted.returncode, 0)
        self.assertEqual(accepted.stdout, baseline.stdout)
        self.assert_rejected_without_details(boundary + " ")

    def test_report_rejects_nonregular_paths_without_blocking(self):
        paths = [self.root, self.root / "missing"]
        if hasattr(os, "mkfifo"):
            fifo = self.root / "fifo"
            os.mkfifo(fifo)
            paths.append(fifo)
        for path in paths:
            with self.subTest(path=path.name):
                result = subprocess.run(
                    [sys.executable, str(Path(__file__).with_name("check-install-report.py")),
                     str(path), "--pins", str(self.pins), "--wheel", str(self.wheel)],
                    capture_output=True, text=True, check=False, timeout=10)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "CI install report rejected\n")


    def test_auxiliary_input_limits_inclusive(self):
        baseline = self.run_report(self.report)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        pins = self.pins.read_bytes()
        self.pins.write_bytes(pins + b" " * (64 * 1024 - len(pins)))
        at_limit = self.run_report(self.report)
        self.assertEqual(at_limit.returncode, 0, at_limit.stderr)
        self.assertEqual(at_limit.stdout, baseline.stdout)
        self.pins.write_bytes(self.pins.read_bytes() + b" ")
        self.assert_rejected_without_details(json.dumps(self.report))
        self.pins.write_bytes(b"\xff")
        self.assert_rejected_without_details(json.dumps(self.report))
        self.pins.write_bytes(pins)
        wheel_bytes = b"x" * (16 * 1024 * 1024)
        for data, expected in ((wheel_bytes, 0), (wheel_bytes + b"x", 1)):
            with self.subTest(size=len(data)):
                self.wheel.write_bytes(data)
                self.report["install"][1]["download_info"]["archive_info"]["hashes"]["sha256"] = hashlib.sha256(data).hexdigest()
                result = self.run_report(self.report)
                self.assertEqual(result.returncode, expected)
                if expected:
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "CI install report rejected\n")

    def test_auxiliary_nonregular_inputs_rejected_without_blocking(self):
        report_path = self.root / "report.json"
        report_path.write_text(json.dumps(self.report), encoding="utf-8")
        for path in (self.pins, self.wheel):
            original = path.read_bytes()
            for kind in ("missing", "directory", "fifo"):
                if kind == "fifo" and not hasattr(os, "mkfifo"):
                    continue
                with self.subTest(path=path.name, kind=kind):
                    path.unlink()
                    if kind == "directory":
                        path.mkdir()
                    elif kind == "fifo":
                        os.mkfifo(path)
                    try:
                        result = subprocess.run(
                            [sys.executable, str(Path(__file__).with_name("check-install-report.py")),
                             str(report_path), "--pins", str(self.pins), "--wheel", str(self.wheel)],
                            capture_output=True, text=True, check=False, timeout=10)
                        self.assertEqual(result.returncode, 1)
                        self.assertEqual(result.stdout, "")
                        self.assertEqual(result.stderr, "CI install report rejected\n")
                    finally:
                        if kind == "directory":
                            path.rmdir()
                        elif kind == "fifo":
                            path.unlink()
                        path.write_bytes(original)




    def test_wheel_url_boundary(self):
        remote = self.remote["download_info"]["url"]
        local = self.local["download_info"]["url"]
        invalid = [
            (0, "\x00" + remote),
            (0, " " + remote),
            (0, remote.replace("https", "ht\ttps")),
            (0, remote.replace("example.invalid", "example.invalid:99999")),
            (0, remote.replace("example.invalid", "example.invalid:abc")),
            (0, remote.replace("example.invalid", "example.invalid:")),
            (0, remote.replace("example.invalid", "example.invalid:0")),
            (0, remote.replace("/example_pkg", "/bad%/example_pkg")),
            (0, remote.replace("/example_pkg", "/bad\\/example_pkg")),
            (1, local + "?synthetic-secret"),
            (1, local + "#synthetic-secret"),
            (1, local + "?"),
            (1, local + "#"),
            (1, local.replace("file", "fi\nle")),
        ]
        baseline = self.run_report(self.report)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        for index, url in invalid:
            with self.subTest(index=index, url=url):
                report = copy.deepcopy(self.report)
                report["install"][index]["download_info"]["url"] = url
                self.assert_rejected_without_details(json.dumps(report))
        for url in (remote.replace("example.invalid", "example.invalid:443"),
                    remote.replace("example_pkg", "example%5Fpkg") + "?token=synthetic-secret"):
            with self.subTest(url=url):
                report = copy.deepcopy(self.report)
                report["install"][0]["download_info"]["url"] = url
                result = self.run_report(report)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, baseline.stdout)
                self.assertEqual(result.stderr, "")

    def test_indexed_wheel_url_hash_fragment(self):
        remote = self.remote["download_info"]["url"]
        digest = self.remote["download_info"]["archive_info"]["hashes"]["sha256"]
        baseline = self.run_report(self.report)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        for suffix in ("#sha256=" + digest,
                       "?token=synthetic-secret#sha256=" + digest):
            with self.subTest(suffix=suffix):
                report = copy.deepcopy(self.report)
                report["install"][0]["download_info"]["url"] = remote + suffix
                result = self.run_report(report)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, baseline.stdout)
                self.assertEqual(result.stderr, "")
        for suffix in ("#sha256=" + "b" * 64, "#sha256=", "#",
                       "#sha256=" + digest + "&sha256=" + "b" * 64,
                       "#sha512=" + "c" * 128, "#sha256%3D" + digest,
                       "#subdirectory=synthetic-secret",
                       "#sha256=" + digest + "#extra"):
            with self.subTest(suffix=suffix):
                report = copy.deepcopy(self.report)
                report["install"][0]["download_info"]["url"] = remote + suffix
                self.assert_rejected_without_details(json.dumps(report))


if __name__ == "__main__":
    unittest.main(verbosity=2)
