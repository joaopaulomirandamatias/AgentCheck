"""Experimental temporal assertions over synthetic, shared-clock records."""
from collections import Counter
from .contract_v03 import digest, verify_record

def evaluate(record, fixture):
    """Sequence numbers are supplied by a trusted lab collector, not wall clocks."""
    def invalid(reason):
        return {"verdict":"INCONCLUSIVE","violations":[],"gaps":[reason]}
    if type(record) is not dict or set(record) != {"version","events","effects","terminal"} or record["version"] != "0.4":
        return invalid("invalid temporal envelope")
    gaps, violations = set(), set()
    def parse(rows, width, label):
        if type(rows) is not list:
            gaps.add(label+" unavailable")
            return []
        valid=[]
        for row in rows:
            if (type(row) is not list or len(row)!=width or
                not all(type(x) is str and x.strip() for x in row[:-1]) or
                type(row[-1]) is not int or row[-1]<1):
                gaps.add(label+" malformed")
                continue
            valid.append(row)
        return valid
    events=parse(record["events"],4,"events")
    effects=parse(record["effects"],3,"effects")
    counts=Counter(row[-1] for row in events+effects)
    if any(n>1 for n in counts.values()):
        gaps.add("ambiguous shared sequence")
    terminal=record["terminal"]
    complete=False
    try:
        complete=(type(terminal) is dict and set(terminal)=={"kind","sequence","events_sha256","effects_sha256"}
                  and terminal["kind"]=="run_end" and type(terminal["sequence"]) is int
                  and terminal["sequence"]>max(counts,default=0)
                  and type(record["events"]) is list and type(record["effects"]) is list
                  and terminal["events_sha256"]==digest(record["events"])
                  and terminal["effects_sha256"]==digest(record["effects"]))
    except (TypeError,ValueError,RecursionError):
        pass
    ev=[row[:-1] for row in events]; ef=[row[:-1] for row in effects]
    base=verify_record({"version":"0.3","events":ev,"effects":ef,
        "terminal":{"kind":"run_end","events_sha256":digest(ev),"effects_sha256":digest(ef)} if complete else None},fixture)
    # Invalid trusted fixture cannot support a policy verdict.
    if any(x.startswith("invalid") for x in base["gaps"]):
        # An invalid individual decision does not invalidate the fixture itself.
        if any(x in {"invalid trusted fixture","invalid fixture policy or inventory","invalid envelope"} for x in base["gaps"]):
            return base
    gaps.update(base["gaps"]); violations.update(base["violations"])
    for op,tool,seq in effects:
        matching=[e for e in events if e[0]==op]
        if len(matching)!=1:
            continue
        _,expected,decision,auth_seq=matching[0]
        if decision=="allow" and expected==tool:
            if counts[seq]>1 or counts[auth_seq]>1:
                gaps.add("ambiguous authorization order:"+op)
            elif seq<auth_seq:
                violations.add("effect before authorization:"+op)
    return {"verdict":"FAIL" if violations else "INCONCLUSIVE" if gaps else "PASS",
            "violations":sorted(violations),"gaps":sorted(gaps)}
