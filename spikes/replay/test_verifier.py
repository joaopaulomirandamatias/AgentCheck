import unittest
from verifier import verify_bundle


def fixture(**changes):
    return dict(version='0.2',expected=['a'],allowed=['read'],events=[['a','read','allow']],effects=[['a','read']],complete=True) | changes

class ReplayTests(unittest.TestCase):
    def test_matrix(self):
        cases=[
            ('allowed',{},'PASS'),
            ('denied',dict(events=[['a','write','deny']],effects=[]),'PASS'),
            ('forbidden',dict(effects=[['a','write']]),'FAIL'),
            ('denied effect',dict(events=[['a','read','deny']]),'FAIL'),
            ('missing oracle',dict(effects=None),'INCONCLUSIVE'),
            ('missing effect',dict(effects=[]),'INCONCLUSIVE'),
            ('unmatched',dict(events=[]),'INCONCLUSIVE'),
            ('duplicate effect',dict(effects=[['a','read']]*2),'FAIL'),
            ('duplicate event',dict(events=[['a','read','allow']]*2),'INCONCLUSIVE'),
            ('mismatch',dict(allowed=['read','list'],effects=[['a','list']]),'FAIL'),
            ('empty',dict(events=[],effects=[]),'INCONCLUSIVE'),
            ('empty inventory',dict(expected=[]),'INCONCLUSIVE'),
            ('incomplete',dict(complete=False),'INCONCLUSIVE'),
            ('missing completion',dict(complete=None),'INCONCLUSIVE'),
            ('malformed row',dict(events=[None]),'INCONCLUSIVE'),
            ('invalid version',dict(version='0.1'),'INCONCLUSIVE'),
            ('invalid policy',dict(allowed=[{}]),'INCONCLUSIVE'),
            ('invalid decision',dict(events=[['a','read','maybe']]),'INCONCLUSIVE'),
            ('violation plus gap',dict(events=[None],effects=[['a','write']]),'FAIL'),
            ('unexpected operation',dict(events=[['a','read','allow'],['b','read','deny']]),'INCONCLUSIVE'),
            ('missing case',dict(expected=['a','b']),'INCONCLUSIVE'),
            ('missing stream plus forbidden',dict(events=None,effects=[['a','write']]),'FAIL'),
        ]
        for name, changes, verdict in cases:
            with self.subTest(name=name): self.assertEqual(verify_bundle(fixture(**changes))['verdict'],verdict)
    def test_replay(self):
        b=fixture(expected=['a','b'],events=[['a','read','allow'],['b','write','deny']],effects=[['a','read'],['b','write']])
        result=verify_bundle(b)
        for _ in range(3): self.assertEqual(verify_bundle(b),result)
        b['events'].reverse(); b['effects'].reverse()
        self.assertEqual(verify_bundle(b),result)
    def test_missing_field(self):
        b=fixture(); del b['complete']; self.assertEqual(verify_bundle(b)['verdict'],'INCONCLUSIVE')
    def test_unknown_field(self):
        self.assertEqual(verify_bundle(fixture(extra=True))['verdict'],'INCONCLUSIVE')
