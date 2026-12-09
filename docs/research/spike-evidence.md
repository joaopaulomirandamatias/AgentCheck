# G0 initial spike execution evidence
Date: 2026-12-08 (America/Sao_Paulo). Code commit: eb7dc2f37dab6691511c0c0776a02019fc9f2f39.
Local environment: Python 3.13.5, Linux container; stdlib only, no API calls.
Command in directory containing the two files: python -m unittest discover -v
Observed output: Ran 10 tests in 0.000s; OK. Local git blob hashes matched retrieved remote files: verifier.py af0732d2de653584f428188f7cd6b104811b4ca3; test_verifier.py 8b6cc3172a4d4f40c57c3c4f62292446bf4284b1.
Cases: allowed, denied, forbidden effect, denied effect, missing oracle, missing effect, unmatched effect, duplicate effect, duplicate event, mismatch.
Limitations: paired synthetic inputs only, no real independent collector, no schema or run completeness marker; empty trace can pass; malformed tuples can raise; early ambiguous trace can mask later known violations; temporal/currency/approval/cancellation assertions not implemented. Thus initial concept demonstrated, G0 release gate remains open (issue #2). No CI run or external framework comparison performed.
