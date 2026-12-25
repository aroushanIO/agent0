"""A valid link can still omit another current decision. Preserve both records."""
from benchmark import Index,build,solve

def cut():
    docs,jobs=build()
    conflicts=[j for j in jobs if j.op=='allow' and j.issue=='conflict']
    for r in docs:
        if r['kind']=='ticket' and len(r['links']['decision'])==2:
            r['links']['decision'].pop()
    return docs,conflicts

if __name__=='__main__':
    docs,jobs=cut()
    idx=Index(docs)
    for m in ['links','checked','sql-small']:
        print(m,sum(solve(j,idx.retrieve(j,m))!=j.gold for j in jobs),'wrong out of',len(jobs))
    idx.db.close()
