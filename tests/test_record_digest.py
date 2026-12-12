"""Bound optional content digests without changing canonical bytes."""
import unittest
from unittest.mock import patch

from agentcheck.contract_v05 import canonical_digest
from agentcheck.record_digest import (
    MAX_DIGEST_BYTES, MAX_DIGEST_DEPTH, MAX_DIGEST_NODES,
    bounded_record_digest,
)


class RecordDigestTests(unittest.TestCase):
    def test_canonical_compatibility(self):
        value = {"z": [None, True, False, -123, 1.5, "\U0001f600\n"], "a": {"b": "x"}}
        self.assertEqual(bounded_record_digest(value), canonical_digest(value))
        self.assertEqual(bounded_record_digest(dict(reversed(list(value.items())))),
                         canonical_digest(value))

    def test_oversized_string_rejected_before_serialization(self):
        with patch("agentcheck.record_digest.canonical_digest") as encode:
            with self.assertRaises(ValueError):
                bounded_record_digest("x" * (MAX_DIGEST_BYTES // 12 + 1))
            encode.assert_not_called()

    def test_oversized_container_rejected_before_serialization(self):
        with patch("agentcheck.record_digest.canonical_digest") as encode:
            with self.assertRaises(ValueError):
                bounded_record_digest([None] * MAX_DIGEST_NODES)
            encode.assert_not_called()

    def test_nested_and_cyclic_objects_rejected_before_serialization(self):
        deep = None
        for _ in range(MAX_DIGEST_DEPTH + 1):
            deep = [deep]
        cyclic = []
        cyclic.append(cyclic)
        with patch("agentcheck.record_digest.canonical_digest") as encode:
            for value in (deep, cyclic):
                with self.subTest(value_type=type(value)), self.assertRaises(ValueError):
                    bounded_record_digest(value)
            encode.assert_not_called()

    def test_shared_references_count_each_occurrence(self):
        shared = ["abcdefghij"]
        with patch("agentcheck.record_digest.MAX_DIGEST_BYTES", 200):
            with self.assertRaises(ValueError):
                bounded_record_digest([shared, shared])
            self.assertEqual(bounded_record_digest(shared), canonical_digest(shared))

    def test_non_json_or_unbounded_numbers_rejected_before_serialization(self):
        with patch("agentcheck.record_digest.canonical_digest") as encode:
            for value in (object(), (1, 2), {1: "x"}, float("inf"), float("nan"), 1 << 4096):
                with self.subTest(value_type=type(value)), self.assertRaises(ValueError):
                    bounded_record_digest(value)
            encode.assert_not_called()
