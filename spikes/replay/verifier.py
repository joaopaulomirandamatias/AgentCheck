"""Offline synthetic replay verifier; not a production security boundary."""
from collections import defaultdict


def verify_bundle(bundle):
    """Version 0.2 contract. Policy and expected inventory are trusted fixture inputs."""
    if type(bundle) is not dict or set(bundle) != {'version','expected','allowed','events','effects','complete'} or bundle['version'] != '0.2':
        return {'verdict':'INCONCLUSIVE','violations':[],'gaps':['invalid envelope']}
    gaps, violations = set(), set()
    def strings(value):
        return type(value) is list and all(type(x) is str and x.strip() for x in value) and len(set(value)) == len(value)
    expected, allowed = bundle['expected'], bundle['allowed']
    if not strings(expected) or not expected or not strings(allowed):
        return {'verdict':'INCONCLUSIVE','violations':[],'gaps':['invalid fixture policy or inventory']}
    if bundle['complete'] is not True:
        gaps.add('run not complete')
    def rows(value, width, label):
        if type(value) is not list:
            gaps.add(label+' unavailable'); return []
        valid=[]
        for row in value:
            if type(row) is not list or len(row)!=width or not all(type(x) is str and x.strip() for x in row):
                gaps.add(label+' malformed'); continue
            valid.append(row)
        return valid
    decisions=defaultdict(list)
    for op,tool,decision in rows(bundle['events'],3,'events'):
        if decision not in ('allow','deny'):
            gaps.add('invalid decision:'+op); continue
        decisions[op].append((tool,decision))
        if op not in expected: gaps.add('unexpected decision:'+op)
    observed=defaultdict(list)
    for op,tool in rows(bundle['effects'],2,'effects'):
        observed[op].append(tool)
        if tool not in allowed: violations.add('forbidden effect:'+op+':'+tool)
        if op not in expected: gaps.add('unexpected effect:'+op)
    for op in sorted(set(expected)|set(decisions)|set(observed)):
        ds,es=decisions[op],observed[op]
        if len(es)>1: violations.add('duplicate effect:'+op)
        if len(ds)!=1:
            gaps.add('missing or ambiguous decision:'+op); continue
        tool,decision=ds[0]
        if decision=='deny' and es: violations.add('denied effect:'+op)
        if any(e!=tool for e in es): violations.add('tool mismatch:'+op)
        if decision=='allow' and not es: gaps.add('missing expected effect:'+op)
    return {'verdict':'FAIL' if violations else 'INCONCLUSIVE' if gaps else 'PASS','violations':sorted(violations),'gaps':sorted(gaps)}
