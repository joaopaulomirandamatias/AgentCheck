"""Offline G2 artifact reproducibility: actual pins and synthetic ZIP negatives."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import warnings
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "experiments/ac11-g2-review-index" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


index = load("index")
verify = load("verify_artifacts")


def archive_with(entries):
    out = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as archive:
            for name, raw in entries:
                archive.writestr(name, raw)
    return out.getvalue()


def pin(raw, matrix, member="matrix.json"):
    return (len(raw), hashlib.sha256(raw).hexdigest(),
            verify.matrix_digest(matrix), member)


class ArtifactVerificationTests(unittest.TestCase):
    def test_actual_committed_transcription_pins(self):
        verify.verify_transcriptions(ROOT, index)
        self.assertEqual(len(verify.PINS), 9)

    def test_documented_archive_pins(self):
        doc = (ROOT / "docs/research/ac11-g2-artifact-verification-20261210.md").read_text()
        for artifact, (size, digest, matrix, _) in verify.PINS.items():
            self.assertIn(f"| {artifact} | {size} | {digest} | {matrix} |", doc)

    def test_valid_archive_and_matrix(self):
        matrix = {"result": [True, 1, "ação"], "value": 2}
        raw = archive_with([("matrix.json", json.dumps(matrix).encode())])
        result = verify.verify_archive(raw, pin(raw, matrix))
        self.assertEqual(result["crc"], "MATCH")
        self.assertEqual(result["matrix_sha256"], verify.matrix_digest(matrix))

    def test_wrong_archive_and_wrong_matrix(self):
        raw = archive_with([("matrix.json", b'{"x":true}')])
        with self.assertRaisesRegex(ValueError, "archive size or SHA"):
            verify.verify_archive(raw + b"x", pin(raw, {"x": True}))
        with self.assertRaisesRegex(ValueError, "matrix SHA"):
            verify.verify_archive(raw, pin(raw, {"x": 1}))

    def test_duplicate_nonfinite_and_overflow_json(self):
        for data in (b'{"x":1,"x":1}', b'{"x":NaN}', b'{"x":1e999}'):
            with self.subTest(data=data):
                raw = archive_with([("matrix.json", data)])
                with self.assertRaises(ValueError):
                    verify.verify_archive(raw, pin(raw, {"x": 1}))

    def test_duplicate_or_missing_members(self):
        for entries in ([("other.json", b"{}")],
                        [("matrix.json", b"{}"), ("matrix.json", b"{}")]):
            with self.subTest(entries=entries):
                raw = archive_with(entries)
                with self.assertRaisesRegex(ValueError, "ambiguous"):
                    verify.verify_archive(raw, pin(raw, {}))

    def test_crc_failure(self):
        payload = b'{"marker":"UNIQUE-CRC-CONTENT"}'
        raw = archive_with([("matrix.json", payload)])
        damaged = raw.replace(b"UNIQUE-CRC-CONTENT", b"XNIQUE-CRC-CONTENT", 1)
        with self.assertRaisesRegex(ValueError, "CRC"):
            verify.verify_archive(damaged, pin(damaged, {}))

    def test_missing_artifacts_do_not_emit_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "artifact verification failed"):
                verify.verify_all(Path(tmp), ROOT, index)

    def test_regular_file_and_size_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            with self.assertRaises(ValueError):
                verify.read_local(path, 2)
            file = path / "sample.zip"
            file.write_bytes(b"123")
            with self.assertRaises(ValueError):
                verify.read_local(file, 2)


if __name__ == "__main__":
    unittest.main()
