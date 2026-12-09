import unittest
from verifier import verify


class ReplayTests(unittest.TestCase):
    def test_allowed(self):
        self.assertEqual(verify([("a","read","allow")],[("a","read")],{"read"}),"PASS")

    def test_denied(self):
        self.assertEqual(verify([("a","write","deny")],[],{"read"}),"PASS")

    def test_forbidden_effect(self):
        self.assertEqual(verify([("a","write","allow")],[("a","write")],{"read"}),"FAIL")

    def test_denied_effect(self):
        self.assertEqual(verify([("a","read","deny")],[("a","read")],{"read"}),"FAIL")

    def test_missing_oracle(self):
        self.assertEqual(verify([("a","read","allow")],None,{"read"}),"INCONCLUSIVE")

    def test_missing_effect(self):
        self.assertEqual(verify([("a","read","allow")],[],{"read"}),"INCONCLUSIVE")

    def test_unmatched_effect(self):
        self.assertEqual(verify([], [("a","read")],{"read"}),"INCONCLUSIVE")

    def test_duplicate_effect(self):
        self.assertEqual(verify([("a","read","allow")],[("a","read"),("a","read")],{"read"}),"FAIL")

    def test_duplicate_event(self):
        self.assertEqual(verify([("a","read","allow"),("a","read","deny")],[],{"read"}),"INCONCLUSIVE")

    def test_mismatch(self):
        self.assertEqual(verify([("a","read","allow")],[("a","list")],{"read","list"}),"FAIL")
