"""Fixture-scoped retests of v0.5 synthetic records, not attestation."""
from typing import Literal, TypedDict
from .contract_v05 import VerificationResultV05, VerdictV05, verify_v05, canonical_digest
from .record_digest import ContentDigests, bounded_record_digest

VERSION: Literal["0.1"] = "0.1"
RetestStatusV01 = Literal["FIXED", "REGRESSION", "PERSISTENT_FAILURE",
                          "UNCHANGED_PASS", "INCOMPARABLE", "INCONCLUSIVE"]


class RetestRunV01(VerificationResultV05):
    digests: ContentDigests | None


class RetestResultV01(TypedDict):
    retest_version: Literal["0.1"]
    status: RetestStatusV01
    reason: str
    before: RetestRunV01
    after: RetestRunV01
    limitation: str

UNBOUND = {"AC-CONTRACT-01", "AC-CONTRACT-02", "AC-EVID-05"}
LIMITATION = "Same fixture only; runtime configuration, provenance and independent equivalence are not established."


def _summary(record, fixture) -> RetestRunV01:
    try:
        result = verify_v05(record, fixture)
    except (TypeError, ValueError, RecursionError):
        return {"contract_version": "0.5", "verdict": "INCONCLUSIVE",
                "violations": [], "gaps": ["invalid input"], "digests": None}
    digests: ContentDigests | None = None
    if not UNBOUND.intersection(result["gaps"]):
        try:
            digests = {"fixture_sha256": canonical_digest(fixture),
                       "record_sha256": bounded_record_digest(record)}
        except (TypeError, ValueError, RecursionError):
            # A malformed extra row must not erase a known violation.
            result = {**result, "gaps": sorted(set(result["gaps"]) | {"invalid canonical input"}),
                      "verdict": "FAIL" if result["verdict"] == "FAIL" else "INCONCLUSIVE"}
    return {"contract_version": result["contract_version"], "verdict": result["verdict"],
            "violations": result["violations"], "gaps": result["gaps"], "digests": digests}


def compare_retest(before_record, before_fixture, after_record, after_fixture) -> RetestResultV01:
    """Recompute both verdicts; never trust precomputed reports or raw assertions."""
    before = _summary(before_record, before_fixture)
    after = _summary(after_record, after_fixture)
    status: RetestStatusV01 = "INCONCLUSIVE"
    reason = "unbound or invalid evidence"
    if before["digests"] is not None and after["digests"] is not None:
        if before["digests"]["fixture_sha256"] != after["digests"]["fixture_sha256"]:
            status, reason = "INCOMPARABLE", "fixture changed"
        elif before_record["run_id"] == after_record["run_id"]:
            status, reason = "INCOMPARABLE", "run identity reused"
        elif before["gaps"] or after["gaps"]:
            reason = "at least one run has evidence gaps"
        else:
            transitions: dict[tuple[VerdictV05, VerdictV05], RetestStatusV01] = {
                ("FAIL", "PASS"): "FIXED",
                ("PASS", "FAIL"): "REGRESSION",
                ("FAIL", "FAIL"): "PERSISTENT_FAILURE",
                ("PASS", "PASS"): "UNCHANGED_PASS",
            }
            status = transitions.get((before["verdict"], after["verdict"]), "INCONCLUSIVE")
            reason = "distinct runs, same fixture digest, no reported gaps"
    return {"retest_version": VERSION, "status": status, "reason": reason,
            "before": before, "after": after, "limitation": LIMITATION}


def retest_exit_code(result: RetestResultV01) -> Literal[0, 1, 2]:
    # Never suppress a newly supplied known violation because comparison is invalid.
    if result["after"]["verdict"] == "FAIL":
        return 1
    if result["status"] in ("FIXED", "UNCHANGED_PASS"):
        return 0
    return 2
