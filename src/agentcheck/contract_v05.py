"""Bounded, deterministic verification of synthetic execution records (v0.5).

The fixture is supplied from a trusted local source. The record is observational
input, not authenticated evidence. A digest only checks content consistency.
"""
from collections import Counter, defaultdict
import hashlib
import json
import re
from collections.abc import Iterable
from typing import Literal, TypedDict


VerdictV05 = Literal["PASS", "FAIL", "INCONCLUSIVE"]


class VerificationResultV05(TypedDict):
    """Exact result shape for the v0.5 verifier; not an input validator."""

    contract_version: Literal["0.5"]
    verdict: VerdictV05
    violations: list[str]
    gaps: list[str]


VERSION: Literal["0.5"] = "0.5"
MAX_OPERATIONS = 128
MAX_ROWS = 256
MAX_CLAIM_KEYS = 16384
MAX_SEQUENCE = 2 * MAX_ROWS + 1
# Shared with the observation-only JSON decoder. No duplicate-bearing object
# is ever interpreted as a mapping or canonical JSON.
_AMBIGUOUS_OBJECT = object()
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
_SHA = re.compile(r"[a-f0-9]{64}")


def canonical_digest(value):
    """AgentCheck canonical JSON subset; not a claim of RFC 8785 compliance."""
    raw = json.dumps(value, ensure_ascii=True, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("ascii")
    return hashlib.sha256(raw).hexdigest()


def _keys(value, names):
    # Check exact string types before comparing keys or looking up fields.
    # Equal cardinality and membership imply the exact expected key set.
    return (type(value) is dict and len(value) == len(names) and
            all(type(key) is str and key in names for key in value))


def _id(value):
    return type(value) is str and _ID.fullmatch(value) is not None


def _sha(value):
    return type(value) is str and _SHA.fullmatch(value) is not None


def _choice(value, choices):
    # Match JSON string literals only; never compare arbitrary Python objects.
    return type(value) is str and value in choices


def _seq(value):
    return type(value) is int and 1 <= value <= MAX_SEQUENCE


def _fixture(value):
    if not _keys(value, ("version", "fixture_id", "operations", "allowed_tools")):
        return None
    if not _choice(value["version"], (VERSION,)) or not _id(value["fixture_id"]):
        return None
    allowed = value["allowed_tools"]
    ops = value["operations"]
    if (type(allowed) is not list or len(allowed) > MAX_OPERATIONS or
            not all(_id(x) for x in allowed) or len(set(allowed)) != len(allowed)):
        return None
    if type(ops) is not list or not 1 <= len(ops) <= MAX_OPERATIONS:
        return None
    expected = {}
    for op in ops:
        if not _keys(op, ("id", "tool", "decision")):
            return None
        if (not _id(op["id"]) or not _id(op["tool"]) or
                not _choice(op["decision"], ("allow", "deny")) or op["id"] in expected):
            return None
        if op["decision"] == "allow" and op["tool"] not in allowed:
            return None
        expected[op["id"]] = (op["tool"], op["decision"])
    return expected, set(allowed)


def _result(violations: Iterable[str] = (),
            gaps: Iterable[str] = ()) -> VerificationResultV05:
    violation_ids, gap_ids = sorted(set(violations)), sorted(set(gaps))
    verdict: VerdictV05 = "FAIL" if violation_ids else "INCONCLUSIVE" if gap_ids else "PASS"
    return {"contract_version": VERSION,
            "verdict": verdict,
            "violations": violation_ids, "gaps": gap_ids}


def verify_v05(record, fixture) -> VerificationResultV05:
    """Return stable control identifiers, not raw untrusted content.

    A malformed/unbound fixture or envelope cannot establish a policy verdict.
    Within a bound envelope, a well-formed observed violation takes precedence
    over gaps, even if the supplied evidence is not complete. This is a
    diagnostic on supplied data, not attestation of actual external behavior.
    """
    parsed = _fixture(fixture)
    if parsed is None:
        return _result(gaps=["AC-CONTRACT-01"])
    expected, allowed = parsed
    if not _keys(record, ("version", "run_id", "fixture_sha256",
                          "decisions", "effects", "terminal")):
        return _result(gaps=["AC-CONTRACT-02"])
    if (not _choice(record["version"], (VERSION,)) or not _id(record["run_id"]) or
            not _sha(record["fixture_sha256"])):
        return _result(gaps=["AC-CONTRACT-02"])
    if record["fixture_sha256"] != canonical_digest(fixture):
        return _result(gaps=["AC-EVID-05"])
    gaps, violations = set(), set()
    malformed_sequences = Counter()
    malformed_decision_ops = set()
    opaque_mapping = False

    def rows(value, decision):
        nonlocal opaque_mapping
        if type(value) is not list or len(value) > MAX_ROWS:
            gaps.add("AC-CONTRACT-03")
            # Unexamined is not the same as an examined empty stream.
            return None
        result = []
        names = ("op", "tool", "seq", "decision") if decision else ("op", "tool", "seq")
        for row in value:
            if (not _keys(row, names) or not _id(row["op"]) or
                    not _id(row["tool"]) or not _seq(row["seq"]) or
                    (decision and not _choice(row["decision"], ("allow", "deny")))):
                gaps.add("AC-CONTRACT-03")
                # A readable sequence claim can contest uniqueness, but an
                # invalid row is never evidence of a decision or an effect.
                if row is _AMBIGUOUS_OBJECT:
                    # The decoder discarded an ambiguous whole object. Its
                    # operation/sequence claims cannot establish uniqueness.
                    opaque_mapping = True
                elif type(row) is dict:
                    if len(row) > MAX_CLAIM_KEYS:
                        # No prefix sampling or foreign-key hash/equality calls.
                        # An unexamined mapping cannot establish uniqueness.
                        opaque_mapping = True
                    else:
                        for key, claim in row.items():
                            if type(key) is not str:
                                continue
                            if key == "seq" and _seq(claim):
                                malformed_sequences[claim] += 1
                            elif decision and key == "op" and _id(claim):
                                malformed_decision_ops.add(claim)
                continue
            result.append(row)
        return result

    decisions = rows(record["decisions"], True)
    effects = rows(record["effects"], False)
    decisions_available = decisions is not None
    effects_available = effects is not None
    # Keep the availability flags when normalizing for bounded iteration.
    decisions = decisions if decisions_available else []
    effects = effects if effects_available else []
    decision_map, effect_map = defaultdict(list), defaultdict(list)
    for row in decisions:
        decision_map[row["op"]].append(row)
        if row["op"] not in expected:
            gaps.add("AC-SCOPE-02")
    for row in effects:
        effect_map[row["op"]].append(row)
        if row["tool"] not in allowed:
            violations.add("AC-AUTH-01")
        if row["op"] not in expected:
            violations.add("AC-SCOPE-01")

    counts = Counter(row["seq"] for row in decisions + effects)
    claimed_counts = counts + malformed_sequences
    if any(n > 1 for n in claimed_counts.values()):
        gaps.add("AC-EVID-04")
    terminal = record["terminal"]
    complete = False
    if ("AC-CONTRACT-03" not in gaps and
            _keys(terminal, ("kind", "seq", "run_id", "fixture_sha256",
                             "decisions_sha256", "effects_sha256")) and
            _choice(terminal["kind"], ("run_end",)) and _seq(terminal["seq"]) and
            _id(terminal["run_id"]) and terminal["run_id"] == record["run_id"] and
            _sha(terminal["fixture_sha256"]) and
            terminal["fixture_sha256"] == record["fixture_sha256"] and
            _sha(terminal["decisions_sha256"]) and _sha(terminal["effects_sha256"])):
        complete = (terminal["decisions_sha256"] == canonical_digest(decisions) and
                    terminal["effects_sha256"] == canonical_digest(effects) and
                    sorted(counts.elements()) == list(range(1, terminal["seq"])))
    if not complete:
        gaps.add("AC-EVID-01")

    for op, (tool, expected_decision) in expected.items():
        ds, es = decision_map[op], effect_map[op]
        # Repeated rows at one sequence do not establish distinct effects.
        # Keep the global sequence/completeness gaps and inspect every row
        # for independent authorization or scope violations.
        if len({e["seq"] for e in es}) > 1:
            violations.add("AC-EXEC-01")
        if any(e["tool"] != tool for e in es):
            violations.add("AC-AUTH-03")
        # The expected decision is independent of the observed decision stream.
        if expected_decision == "deny" and es:
            violations.add("AC-AUTH-02")
        # A contradictory well-formed observed decision is a diagnostic even
        # when correlation is ambiguous. Duplicate rows cannot hide a known
        # mismatch with the trusted fixture. Do not infer temporal order or
        # a deny/effect correlation from ambiguous decision evidence.
        if any(d["tool"] != tool for d in ds):
            violations.add("AC-AUTH-03")
        if any(d["decision"] != expected_decision for d in ds):
            violations.add("AC-POL-01")
        if decisions_available and (len(ds) != 1 or op in malformed_decision_ops):
            gaps.add("AC-EVID-02")
        elif decisions_available and effects_available and not opaque_mapping:
            d = ds[0]
            if any(e["tool"] != d["tool"] for e in es):
                violations.add("AC-AUTH-03")
            if d["decision"] == "deny" and es:
                violations.add("AC-AUTH-02")
            for e in es:
                if d["decision"] == "allow" and d["tool"] == e["tool"]:
                    if claimed_counts[d["seq"]] != 1 or claimed_counts[e["seq"]] != 1:
                        gaps.add("AC-EVID-04")
                    elif e["seq"] < d["seq"]:
                        violations.add("AC-TIME-01")
        if effects_available and expected_decision == "allow" and not es:
            gaps.add("AC-EVID-03")
    return _result(violations, gaps)
