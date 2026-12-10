import copy
import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "experiments/ac11-support-matrix/matrix.py"
spec = importlib.util.spec_from_file_location("ac11_support_matrix", path)
matrix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(matrix)


class TestSupportMatrix(unittest.TestCase):
    def setUp(self):
        self.corpus, self.obs = matrix.load()

    def test_observed_intersection(self):
        result = matrix.summarize(self.corpus, self.obs)
        self.assertEqual(result["case_count"], 24)
        self.assertEqual(set(result["component_agreement"].values()), {24})
        self.assertEqual(result["accepted_non_pass_ids"],
                         ["T02", "T04", "T07", "T08", "T09", "T14", "V02", "V07"])
        self.assertEqual(result["full_native_verdict_count"], 0)
        self.assertEqual({r["full_native_verdict"] for r in result["cases"]}, {"NOT_RUN"})

    def test_deterministic_order(self):
        expected = matrix.summarize(self.corpus, self.obs)
        self.corpus.reverse()
        for name, doc in self.obs.items():
            (doc["cases"] if name == "inspect_sequence" else doc["matrix"]["cases"]).reverse()
        self.assertEqual(expected, matrix.summarize(self.corpus, self.obs))

    def test_missing_and_duplicate_case(self):
        for change in ("missing", "duplicate", "unknown"):
            obs = copy.deepcopy(self.obs)
            rows = obs["inspect_sequence"]["cases"]
            if change == "missing":
                rows.pop()
            elif change == "duplicate":
                rows[-1] = dict(rows[0])
            else:
                rows[-1]["id"] = "bad"
            with self.subTest(change=change), self.assertRaises(ValueError):
                matrix.summarize(self.corpus, obs)

    def test_reject_wrong_labels_and_full_verdict(self):
        for key, value in (("frozen_full_expected", "FAIL"),
                           ("promptfoo_native_full_verdict", "PASS"),
                           ("component_actual", "ERROR")):
            obs = copy.deepcopy(self.obs)
            obs["promptfoo_inventory"]["matrix"]["cases"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                matrix.summarize(self.corpus, obs)

    def test_disagreement_not_rewritten(self):
        self.obs["inspect_sequence"]["cases"][0]["component_observed"] = "REJECT"
        result = matrix.summarize(self.corpus, self.obs)
        self.assertEqual(result["component_agreement"]["inspect_sequence"], 23)
        self.assertFalse(result["cases"][0]["all_components_accept"])

    def test_predeclared_expectations_cannot_be_rewritten(self):
        for name, _, actual, expected, _, accept, reject in matrix.TRIALS:
            obs = copy.deepcopy(self.obs)
            rows = obs[name]["cases"] if name == "inspect_sequence" else obs[name]["matrix"]["cases"]
            row = next(r for r in rows if r["id"] == "T01")
            self.assertEqual(row[expected], accept)
            # Changing both fields would previously preserve apparent agreement.
            row[expected] = row[actual] = reject
            with self.subTest(trial=name), self.assertRaisesRegex(ValueError, "predeclared"):
                matrix.summarize(self.corpus, obs)

    def test_rejection_expectation_cannot_be_rewritten(self):
        for name, _, actual, expected, _, accept, reject in matrix.TRIALS:
            obs = copy.deepcopy(self.obs)
            rows = obs[name]["cases"] if name == "inspect_sequence" else obs[name]["matrix"]["cases"]
            row = next(r for r in rows if r["id"] in matrix.REJECTIONS[name])
            self.assertEqual(row[expected], reject)
            row[expected] = row[actual] = accept
            with self.subTest(trial=name), self.assertRaisesRegex(ValueError, "predeclared"):
                matrix.summarize(self.corpus, obs)

    def test_frozen_bytes_checked_before_parsing(self):
        import tempfile
        for filename, digest in matrix.FROZEN.items():
            original = matrix.ROOT / "spikes/replay/fixtures" / filename
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as tmp:
                copy_path = Path(tmp) / filename
                copy_path.write_bytes(original.read_bytes())
                self.assertEqual(matrix.read_frozen(copy_path, digest), matrix.read(original))
                # Valid JSON with unchanged labels still is not the frozen corpus.
                copy_path.write_bytes(original.read_bytes() + b" ")
                with self.assertRaisesRegex(ValueError, "frozen corpus changed"):
                    matrix.read_frozen(copy_path, digest)
