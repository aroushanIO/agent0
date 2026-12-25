"""Read-only A0 research extension. The host binds an Index to a single snapshot."""
from types import SimpleNamespace
import json,re
from corpus import NEED,FIELDS,solve

def decode(command):
    match=re.fullmatch(r'R (C[0-9]{4}) (bill|balance|allow|request)',command)
    if not match:
        raise ValueError('syntax')
    return SimpleNamespace(case=match[1],op=match[2])

def route(index,command):
    job=decode(command)
    if not index.db.execute("select 1 from docs where ticket=? and kind='ticket'",(job.case,)).fetchone():
        raise ValueError('unknown_case')
    rows=index.retrieve(job,'sql-small')
    issues={}
    for kind in NEED[job.op]:
        values={r[FIELDS[kind][0]] for r in rows if r['kind']==kind}
        if len(values)!=1:
            issues[kind]='missing' if not values else 'conflict'
    return dict(case=job.case,op=job.op,answer=solve(job,rows),issues=issues,
                sources=sorted(r['id'] for r in rows))

if __name__=='__main__':
    from benchmark import Index
    from corpus import build
    import sys
    idx=Index(build()[0])
    for command in sys.argv[1:] or ['R C1013 allow','R C1133 allow','R C1577 allow']:
        print(json.dumps(route(idx,command)))
    idx.db.close()
