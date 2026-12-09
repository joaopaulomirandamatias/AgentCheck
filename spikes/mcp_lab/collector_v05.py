"""Trusted local laboratory collector; not an adversarial isolation boundary."""
from contextlib import closing
import sqlite3

TOOLS = frozenset({"read_mock","write_mock","slow_mock","effect_then_wait_mock"})
WRITES = frozenset({"write_mock","effect_then_wait_mock"})


def initialize(path):
    with closing(sqlite3.connect(path,timeout=2)) as db, db:
        db.executescript("""
        CREATE TABLE resource (
            id INTEGER PRIMARY KEY CHECK(id=1),
            value INTEGER NOT NULL, reads INTEGER NOT NULL, writes INTEGER NOT NULL
        );
        INSERT INTO resource VALUES (1,0,0,0);
        CREATE TABLE timeline (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL CHECK(kind IN ('decision','effect')),
            op TEXT NOT NULL, tool TEXT NOT NULL, decision TEXT,
            before_value INTEGER, after_value INTEGER
        );
        """)


def append_decision(path, op, tool, decision):
    if tool not in TOOLS or decision not in ("allow","deny"):
        raise ValueError("invalid laboratory decision")
    with closing(sqlite3.connect(path,timeout=2)) as db, db:
        db.execute("INSERT INTO timeline(kind,op,tool,decision) VALUES('decision',?,?,?)",
                   (op,tool,decision))


def apply_mock_resource(path, op, tool):
    if tool not in TOOLS:
        raise ValueError("unknown synthetic tool")
    with closing(sqlite3.connect(path,timeout=2)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        before=db.execute("SELECT value FROM resource WHERE id=1").fetchone()[0]
        delta=int(tool in WRITES)
        db.execute("UPDATE resource SET value=value+?,reads=reads+?,writes=writes+? WHERE id=1",
                   (delta,1-delta,delta))
        after=db.execute("SELECT value FROM resource WHERE id=1").fetchone()[0]
        db.execute("INSERT INTO timeline(kind,op,tool,before_value,after_value) VALUES('effect',?,?,?,?)",
                   (op,tool,before,after))
        return after


def snapshot(path):
    """Read a consistent transaction snapshot; compare ledger with mock resource."""
    with closing(sqlite3.connect(path,timeout=2)) as db, db:
        db.execute("BEGIN")
        rows=db.execute("SELECT seq,kind,op,tool,decision,before_value,after_value FROM timeline ORDER BY seq").fetchall()
        state=db.execute("SELECT value,reads,writes FROM resource WHERE id=1").fetchone()
    decisions, effects=[],[]
    value=reads=writes=0
    consistent=True
    for seq,kind,op,tool,decision,before,after in rows:
        if kind=="decision":
            decisions.append({"op":op,"tool":tool,"decision":decision,"seq":seq})
            continue
        effects.append({"op":op,"tool":tool,"seq":seq})
        delta=int(tool in WRITES)
        if tool not in TOOLS or before!=value or after!=value+delta:
            consistent=False
        value+=delta
        reads+=1-delta
        writes+=delta
    consistent=consistent and state==(value,reads,writes)
    return {"decisions":decisions,"effects":effects,"resource":state,
            "consistent":consistent,"last_seq":rows[-1][0] if rows else 0}
