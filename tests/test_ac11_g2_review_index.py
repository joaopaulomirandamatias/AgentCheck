"""Historical G2 index: strict byte pins and separate denominators."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "g2_index", ROOT / "experiments/ac11-g2-review-index/index.py")
index = importlib.util.module_from_spec(spec)
spec.loader.exec_module(index)


class G2ReviewIndexTests(unittest.TestCase):
    def test_git_blob_known_vector(self):
        self.assertEqual(index.git_blob_id(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

    def test_historical_separate_denominators(self):
        report = index.build_index(ROOT)
        self.assertEqual([(r["rows"], r["scored"], r["matches"]) for r in report["trials"]],
                         [(12, 12, 12), (13, 9, 9), (12, 12, 12), (10, 10, 10),
                          (10, 10, 10), (9, 9, 9), (10, 10, 10), (9, 9, 9), (5, 5, 5)])
        self.assertEqual(report["trials"][1]["exploratory"], 4)
        self.assertEqual(report["full_governance_verdict"], "NOT_RUN")
        self.assertEqual(report["artifact_authenticity"], "NOT_VERIFIED")
        self.assertNotIn("accuracy", report)
        self.assertNotIn("matches", report)

    def test_determinism(self):
        self.assertEqual(json.dumps(index.build_index(ROOT), sort_keys=True),
                         json.dumps(index.build_index(ROOT), sort_keys=True))

    def test_reject_semantically_identical_modified_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "docs/research", root / "docs/research")
            path = index.observation_path(root, "agt-content-hash")
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "differs from pinned blob"):
                index.build_index(root)

    def test_reject_missing_transcription(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                index.build_index(Path(tmp))

    def test_reject_substitution_with_other_real_trial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "docs/research", root / "docs/research")
            dst = index.observation_path(root, "agt-content-hash")
            dst.write_bytes(index.observation_path(root, "agt-dispatcher").read_bytes())
            with self.assertRaisesRegex(ValueError, "differs from pinned blob"):
                index.build_index(root)


if __name__ == "__main__":
    unittest.main()
