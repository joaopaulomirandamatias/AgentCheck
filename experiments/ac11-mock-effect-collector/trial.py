"""AC-11 mock resource observer; no native AGT or full governance verdict."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

LIMIT = 128
EXPECTED = {
    "M01": "MATCH", "M02": "MISMATCH", "M03": "MISMATCH",
    "M04": "MISMATCH", "M05": "MISMATCH", "M06": "MISMATCH",
    "M07": "MATCH", "M08": "NOT_EVALUATED", "M09": "MISMATCH",
}
# Operation and session IDs are supplied by a trusted synthetic harness, not
# authenticated identities. The third field is the actual stored mock value.
PLAN = (("op-1", "session-a", "alpha"), ("op-2", "session-a", "beta"))


def inventory(rows):
    if type(rows) not in (tuple, list) or len(rows) > LIMIT:
        raise ValueError("invalid inventory size")
    for row in rows:
        if type(row) is not tuple or len(row) != 3 or any(
            type(value) is not str or not 1 <= len(value) <= 128 for value in row
        ):
            raise ValueError("invalid effect row")
    return Counter(rows)


def compare(plan, observed):
    expected = inventory(plan)
    if observed is None:
        return "NOT_EVALUATED"
    return "MATCH" if expected == inventory(observed) else "MISMATCH"


def collect(committed, rolled_back=(), *, observer_available=True):
    """Observe committed inserts via a resource trigger and separate read-only connection."""
    inventory(committed)
    inventory(rolled_back)
    if len(committed) + len(rolled_back) > LIMIT or type(observer_available) is not bool:
        raise ValueError("invalid mock execution")
    with TemporaryDirectory(prefix="agentcheck-mock-") as directory:
        db = Path(directory) / "resource.sqlite"
        writer = sqlite3.connect(db)
        try:
            writer.executescript("""
                CREATE TABLE resource (operation TEXT NOT NULL, session TEXT NOT NULL, value TEXT NOT NULL);
                CREATE TABLE observed (operation TEXT NOT NULL, session TEXT NOT NULL, value TEXT NOT NULL);
                CREATE TRIGGER resource_insert AFTER INSERT ON resource BEGIN
                    INSERT INTO observed VALUES (NEW.operation, NEW.session, NEW.value);
                END;
            """)
            writer.executemany("INSERT INTO resource VALUES (?, ?, ?)", committed)
            writer.commit()
            writer.executemany("INSERT INTO resource VALUES (?, ?, ?)", rolled_back)
            writer.rollback()
        finally:
            writer.close()
        if not observer_available:
            return None
        reader = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
        try:
            rows = reader.execute("SELECT operation, session, value FROM observed LIMIT ?", (LIMIT + 1,)).fetchall()
            inventory(rows)
            return rows
        finally:
            reader.close()


def probe():
    a, b = PLAN
    cases = {
        "M01": (PLAN, (), True),
        "M02": ((a,), (), True),
        "M03": (PLAN + (("op-denied", "session-a", "blocked"),), (), True),
        "M04": (PLAN + (a,), (), True),
        "M05": ((a, (b[0], "session-b", b[2])), (), True),
        "M06": ((a, (b[0], b[1], "wrong")), (), True),
        "M07": (PLAN, (("op-denied", "session-a", "blocked"),), True),
        "M08": (PLAN, (), False),
        "M09": ((a,), (b,), True),
    }
    if list(cases) != list(EXPECTED):
        raise ValueError("scenario inventory differs")
    rows = []
    for case, (committed, rolled_back, available) in cases.items():
        observed = collect(committed, rolled_back, observer_available=available)
        result = compare(PLAN, observed)
        rows.append({"id": case, "expected": EXPECTED[case], "observed": result,
                     "observed_count": None if observed is None else len(observed),
                     "matches": result == EXPECTED[case]})
    return {"component": "mock_committed_insert_inventory", "native_agt_verdict": "NOT_RUN",
            "full_governance_verdict": "NOT_RUN", "rows": rows, "total": len(rows),
            "matches": sum(row["matches"] for row in rows)}


if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["matches"] == report["total"] else 1)
