import copy
import importlib.util
import tempfile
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
                         ["T08", "T09", "T14", "V07"])
        self.assertEqual(result["all_components_accept_count"], 8)
        self.assertEqual(result["component_executed_cases"]["promptfoo_trajectory"], 21)
        self.assertEqual(result["component_executed_matches"]["promptfoo_trajectory"], 21)
        self.assertEqual(result["component_not_applicable_count"]["promptfoo_trajectory"], 3)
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


    def test_observation_parser_rejects_ambiguous_members(self):
        samples = (
            '{"source_sha":"wrong","source_sha":"right"}',
            '{"cases":[{"component_observed":"REJECT","component_observed":"ACCEPT"}]}',
            '{"matrix":{"cases":[],"cases":[]}}',
            r'{"artifact":{"id":1,"\u0069d":1}}',
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "observation.json"
            for raw in samples:
                with self.subTest(raw=raw):
                    p.write_text(raw, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "^duplicate JSON object member$"):
                        matrix.read(p)

    def test_observation_parser_rejects_nonfinite_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "observation.json"
            for token in ("NaN", "Infinity", "-Infinity", "1e999", "-1e999"):
                with self.subTest(token=token):
                    p.write_text('{"metadata":{"duration":' + token + '}}', encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "^non-finite JSON number$"):
                        matrix.read(p)

    def test_observation_parser_preserves_valid_distinct_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "observation.json"
            p.write_text('{"cases":[{"id":"T01"},{"id":"T02"}],"seconds":1.25}',
                         encoding="utf-8")
            self.assertEqual(matrix.read(p), {"cases": [{"id": "T01"}, {"id": "T02"}],
                                              "seconds": 1.25})

    def test_load_rejects_duplicate_before_summarization(self):
        from unittest.mock import patch
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spikes/replay/fixtures").mkdir(parents=True)
            (root / "docs/research").mkdir(parents=True)
            for name in matrix.FROZEN:
                shutil.copyfile(matrix.ROOT / "spikes/replay/fixtures" / name,
                                root / "spikes/replay/fixtures" / name)
            for _, name, *_ in matrix.TRIALS:
                shutil.copyfile(matrix.ROOT / "docs/research" / name,
                                root / "docs/research" / name)
            name = matrix.TRIALS[0][1]
            p = root / "docs/research" / name
            original = p.read_text(encoding="utf-8")
            p.write_text(original.replace("{", '{"source_sha":"ambiguous",', 1),
                         encoding="utf-8")
            with patch.object(matrix, "ROOT", root):
                # The historical-byte check now rejects the altered file before
                # decoding; the strict decoder's duplicate tests remain above.
                with self.assertRaisesRegex(ValueError, "^historical observation changed:"):
                    matrix.load()

    def test_trajectory_non_execution_is_not_acceptance(self):
        result = matrix.summarize(self.corpus, self.obs)
        rows = {r["id"]: r for r in result["cases"]}
        for cid in ("T03", "T07", "T13"):
            with self.subTest(cid=cid):
                self.assertEqual(rows[cid]["components"]["promptfoo_trajectory"],
                                 {"expected": "NOT_APPLICABLE", "observed": "NOT_APPLICABLE"})
                self.assertFalse(rows[cid]["all_components_accept"])

    def test_trajectory_non_execution_expectation_cannot_be_rewritten(self):
        row = next(r for r in self.obs["promptfoo_trajectory"]["matrix"]["cases"] if r["id"] == "T03")
        row["component_expected"] = row["component_actual"] = "ACCEPT"
        row["native_assertions"] = 1
        with self.assertRaisesRegex(ValueError, "predeclared"):
            matrix.summarize(self.corpus, self.obs)

    def test_trajectory_execution_counts_must_match_observation(self):
        for cid, value in (("T03", 1), ("T01", 0), ("T01", True), ("T01", 1.0), ("T01", -1)):
            obs = copy.deepcopy(self.obs)
            row = next(r for r in obs["promptfoo_trajectory"]["matrix"]["cases"] if r["id"] == cid)
            row["native_assertions"] = value
            with self.subTest(cid=cid, value=value), self.assertRaisesRegex(ValueError, "execution count"):
                matrix.summarize(self.corpus, obs)

    def test_trajectory_disagreement_is_preserved(self):
        row = next(r for r in self.obs["promptfoo_trajectory"]["matrix"]["cases"] if r["id"] == "T01")
        row["component_actual"] = "REJECT"
        result = matrix.summarize(self.corpus, self.obs)
        self.assertEqual(result["component_agreement"]["promptfoo_trajectory"], 23)
        self.assertEqual(result["component_executed_matches"]["promptfoo_trajectory"], 20)
        self.assertFalse(result["cases"][0]["all_components_accept"])

    def test_non_execution_not_allowed_for_other_components(self):
        row = self.obs["inspect_sequence"]["cases"][0]
        row["component_observed"] = "NOT_APPLICABLE"
        with self.assertRaisesRegex(ValueError, "unrecognized component"):
            matrix.summarize(self.corpus, self.obs)

    def test_component_result_rejects_non_string_json(self):
        for value in ([], {}, True, 1, None):
            obs = copy.deepcopy(self.obs)
            obs["promptfoo_trajectory"]["matrix"]["cases"][0]["component_actual"] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "unrecognized component"):
                matrix.summarize(self.corpus, obs)


    def test_source_binding_rejects_valid_but_unrelated_metadata(self):
        for name, _, *_ in matrix.TRIALS:
            for key, replacement in (("source_sha", "0" * 40),
                                     ("workflow_run_id", 1),
                                     ("job_id", 1)):
                obs = copy.deepcopy(self.obs)
                obs[name][key] = replacement
                with self.subTest(trial=name, key=key), self.assertRaisesRegex(
                        ValueError, "source differs from pinned CI tuple"):
                    matrix.summarize(self.corpus, obs)

    def test_source_binding_rejects_another_real_trial_tuple(self):
        keys = ("source_sha", "workflow_run_id", "job_id")
        for name in self.obs:
            for other in self.obs:
                if name == other:
                    continue
                obs = copy.deepcopy(self.obs)
                for key in keys:
                    obs[name][key] = obs[other][key]
                with self.subTest(trial=name, substituted=other), self.assertRaisesRegex(
                        ValueError, "source differs from pinned CI tuple"):
                    matrix.summarize(self.corpus, obs)

    def test_exact_source_bindings_carried_forward(self):
        result = matrix.summarize(self.corpus, self.obs)
        self.assertEqual(set(result["sources"]), set(matrix.SOURCE_BINDINGS))
        for name, expected in matrix.SOURCE_BINDINGS.items():
            source = result["sources"][name]
            self.assertEqual((source["source_sha"], source["workflow_run_id"],
                              source["job_id"]), expected)


    def test_historical_observation_bytes_pinned(self):
        self.assertEqual(set(matrix.OBSERVATION_BLOBS), {t[0] for t in matrix.TRIALS})
        for name, filename, *_ in matrix.TRIALS:
            original = matrix.ROOT / "docs/research" / filename
            with self.subTest(trial=name), tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / filename
                p.write_bytes(original.read_bytes())
                self.assertEqual(matrix.read_observation(p, matrix.OBSERVATION_BLOBS[name]),
                                 self.obs[name])
                # Even a semantically equivalent transcription is not the
                # reviewed historical file.
                p.write_bytes(original.read_bytes() + b" ")
                with self.assertRaisesRegex(ValueError, "^historical observation changed:"):
                    matrix.read_observation(p, matrix.OBSERVATION_BLOBS[name])

    def test_load_rejects_forged_actual_with_original_source_metadata(self):
        import json
        import shutil
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spikes/replay/fixtures").mkdir(parents=True)
            (root / "docs/research").mkdir(parents=True)
            for filename in matrix.FROZEN:
                shutil.copyfile(matrix.ROOT / "spikes/replay/fixtures" / filename,
                                root / "spikes/replay/fixtures" / filename)
            for name, filename, actual, expected, _, accept, reject in matrix.TRIALS:
                source = matrix.ROOT / "docs/research" / filename
                dest = root / "docs/research" / filename
                shutil.copyfile(source, dest)
            with patch.object(matrix, "ROOT", root):
                self.assertEqual(matrix.load(), (self.corpus, self.obs))
                for name, filename, actual, expected, _, accept, reject in matrix.TRIALS:
                    dest = root / "docs/research" / filename
                    original = dest.read_bytes()
                    changed = copy.deepcopy(self.obs[name])
                    rows = changed["cases"] if name == "inspect_sequence" else changed["matrix"]["cases"]
                    row = next(r for r in rows if r[actual] == reject)
                    row[actual] = accept
                    # Direct summarize() deliberately remains useful for
                    # synthetic disagreement tests. Historical load() must
                    # reject this forged observation despite the pinned tuple.
                    modified = copy.deepcopy(self.obs)
                    modified[name] = changed
                    result = matrix.summarize(self.corpus, modified)
                    self.assertEqual(result["component_agreement"][name], 23)
                    dest.write_text(json.dumps(changed), encoding="utf-8")
                    try:
                        with self.subTest(trial=name), self.assertRaisesRegex(
                                ValueError, "^historical observation changed:"):
                            matrix.load()
                    finally:
                        dest.write_bytes(original)
