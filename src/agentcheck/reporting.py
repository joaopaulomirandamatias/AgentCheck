"""Conservative, offline reports for the v0.5 synthetic verifier only."""
from html import escape
from typing import Literal, TypedDict
from .catalog import control_catalog
from .contract_v05 import VERSION, VerificationResultV05, VerdictV05, canonical_digest, verify_v05
from .record_digest import ContentDigests, bounded_record_digest

CoverageStatus = Literal["PASS", "FAIL", "INCONCLUSIVE", "NOT_EVALUATED"]


class ReportControlV01(TypedDict):
    id: str
    title: str
    severity: Literal["high", "not-rated"]
    evidence_basis: str
    status: CoverageStatus
    basis: str


class ReportCoverageV01(TypedDict):
    PASS: int
    FAIL: int
    INCONCLUSIVE: int
    NOT_EVALUATED: int


class ReportV01(TypedDict):
    report_version: Literal["0.1"]
    contract_version: Literal["0.5"]
    catalog_version: Literal["0.2"]
    verdict: VerdictV05
    input_error: bool
    unmapped_diagnostic: bool
    digests: ContentDigests | None
    violations: list[str]
    gaps: list[str]
    coverage: ReportCoverageV01
    controls: list[ReportControlV01]
    limitations: list[str]


LIMITATIONS = [
    "Synthetic fixture only; no production security or standards conformance claim.",
    "Fixture and collector trust are assumptions; digests do not authenticate evidence.",
    "Positive coverage is credited only for complete passing runs and applicable checks.",
    "Diagnostic IDs identify findings, not individual operation-level evidence.",
    "Evidence basis describes possible check inputs, not evidence verified for an individual finding.",
    "Unexamined streams and opaque malformed mappings cannot establish event uniqueness; content digests do not establish evidence validity."
]
COVERAGE_ORDER = ("PASS", "FAIL", "INCONCLUSIVE", "NOT_EVALUATED")
DIGEST_ORDER = ("fixture_sha256", "record_sha256")

# These checks are exercised by every valid, complete, nonempty v0.5 run.
ALWAYS = {"AC-CONTRACT-01", "AC-CONTRACT-02", "AC-CONTRACT-03",
          "AC-EVID-01", "AC-EVID-02", "AC-EVID-04", "AC-EVID-05",
          "AC-SCOPE-02", "AC-POL-01", "AC-AUTH-03"}
# Positive checks requiring actual effects, or an explicit expected denial.
ALLOW = {"AC-AUTH-01", "AC-SCOPE-01", "AC-EXEC-01", "AC-TIME-01", "AC-EVID-03"}
DENY = {"AC-AUTH-02"}


def _summarize(result: VerificationResultV05, fixture, record, input_error: bool = False) -> ReportV01:
    catalog = control_catalog()
    known = {c["id"] for c in catalog["controls"]}
    violations, gaps = set(result["violations"]), set(result["gaps"])
    unknown = bool((violations | gaps) - known)
    verdict: VerdictV05 = "FAIL" if violations or result["verdict"] == "FAIL" else (
        "INCONCLUSIVE" if gaps or unknown or input_error or result["verdict"] != "PASS" else "PASS")
    applicable = set()
    if verdict == "PASS":
        # Only called after the verifier validated all fields and the complete seal.
        applicable = set(ALWAYS)
        decisions = {op["decision"] for op in fixture["operations"]}
        if "allow" in decisions:
            applicable.update(ALLOW)
        if "deny" in decisions:
            applicable.update(DENY)
    controls: list[ReportControlV01] = []
    for c in sorted(catalog["controls"], key=lambda item: item["id"]):
        code = c["id"]
        status: CoverageStatus
        if code in violations:
            status, basis = "FAIL", "violation diagnostic"
        elif code in gaps:
            status, basis = "INCONCLUSIVE", "evidence-gap diagnostic"
        elif code in applicable:
            status, basis = "PASS", "applicable check in complete passing synthetic run"
        else:
            status, basis = "NOT_EVALUATED", "no positive coverage credited"
        controls.append({"id": code, "title": c["title"], "severity": c["severity"],
                         "evidence_basis": c["evidence"], "status": status, "basis": basis})
    # Digest only a verified fixture/record binding; omit raw payloads and identifiers.
    digests: ContentDigests | None = None
    if not input_error and not gaps.intersection({"AC-CONTRACT-01", "AC-CONTRACT-02", "AC-EVID-05"}):
        try:
            digests = {"fixture_sha256": canonical_digest(fixture),
                       "record_sha256": bounded_record_digest(record)}
        except (TypeError, ValueError, RecursionError):
            pass
    coverage: ReportCoverageV01 = {
        "PASS": sum(c["status"] == "PASS" for c in controls),
        "FAIL": sum(c["status"] == "FAIL" for c in controls),
        "INCONCLUSIVE": sum(c["status"] == "INCONCLUSIVE" for c in controls),
        "NOT_EVALUATED": sum(c["status"] == "NOT_EVALUATED" for c in controls),
    }
    return {"report_version": "0.1", "contract_version": VERSION,
            "catalog_version": catalog["version"], "verdict": verdict,
            "input_error": input_error, "unmapped_diagnostic": unknown,
            "digests": digests,
            "violations": sorted(violations & known), "gaps": sorted(gaps & known),
            "coverage": coverage,
            "controls": controls, "limitations": list(LIMITATIONS)}


def create_report(record, fixture) -> ReportV01:
    return _summarize(verify_v05(record, fixture), fixture, record)


def invalid_input_report() -> ReportV01:
    return _summarize({"contract_version": VERSION, "verdict": "INCONCLUSIVE", "violations": [], "gaps": []},
                      None, None, input_error=True)


def render_html(report: ReportV01) -> str:
    """Static HTML; every dynamic string is escaped, no scripts or external resources."""
    e = lambda value: escape(str(value), quote=True)
    rows = "".join("<tr>" + "".join("<td>" + e(c[k]) + "</td>" for k in
                    ("id", "title", "severity", "status", "basis", "evidence_basis")) + "</tr>"
                   for c in report["controls"])
    coverage = " | ".join(e(k) + ": " + e(report["coverage"][k]) for k in COVERAGE_ORDER)
    limitations = "".join("<li>" + e(x) + "</li>" for x in report["limitations"])
    diagnostics = "<p>Violations: " + e(", ".join(report["violations"]) or "none reported") + "</p>"
    diagnostics += "<p>Gaps: " + e(", ".join(report["gaps"]) or "none reported") + "</p>"
    if report["input_error"]:
        diagnostics += "<p>Input invalid or unreadable.</p>"
    if report["unmapped_diagnostic"]:
        diagnostics += "<p>Unmapped diagnostic present; inspect verifier/catalog versions.</p>"
    digests = "".join("<dt>" + e(k) + "</dt><dd>" + e(report["digests"][k]) + "</dd>"
                      for k in DIGEST_ORDER) if report["digests"] is not None else ""
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentCheck experimental report</title>
<style>body{font:16px system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#172033}table{width:100%;border-collapse:collapse}th,td{border:1px solid #bbc4d0;padding:.5rem;text-align:left;vertical-align:top}th{background:#e9eef5}dd{overflow-wrap:anywhere}section{overflow-x:auto}</style>
</head><body><h1>AgentCheck experimental report</h1>""" + (
        "<p>Report " + e(report["report_version"]) + " | Contract " + e(report["contract_version"]) +
        " | Catalog " + e(report["catalog_version"]) + "</p><h2>Verdict: " + e(report["verdict"]) +
        "</h2><p>" + coverage + "</p>" + diagnostics +
        "<h2>Control coverage</h2><section><table><thead><tr><th>ID</th><th>Control</th><th>Severity</th>"
        "<th>Status</th><th>Coverage basis</th><th>Evidence basis</th></tr></thead><tbody>" +
        rows + "</tbody></table></section><h2>Content digests</h2>" +
        ("<dl>" + digests + "</dl>" if digests else "<p>Not available.</p>") +
        "<h2>Limitations</h2><ul>" + limitations + "</ul></body></html>\n")
