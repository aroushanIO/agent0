"""Retrieval and independent evidence scoring on an immutable SQLite snapshot."""
import json,sqlite3,statistics,time,random
from functools import lru_cache
import numpy as np
import tiktoken
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from corpus import build,solve,NEED,FIELDS,QUESTIONS

MODES=('full','lsa5','case5','sql','sql-small','links','checked')
enc=tiktoken.get_encoding('o200k_base')
def pack(value):
    return json.dumps(value,separators=(',',':'))
def compact(rows):
    return [{k:r[k] for k in ('id','case','kind','status',*FIELDS[r['kind']])} for r in rows]
def payload(rows):
    return '\n'.join(map(pack,rows))
@lru_cache(maxsize=2000)
def tokens(text):
    return len(enc.encode_ordinary(text))

class Index:
    def __init__(self,docs):
        self.docs=docs
        self.db=sqlite3.connect(':memory:')
        self.db.execute('create table docs (id text primary key, ticket text, kind text, status text, body text)')
        self.db.executemany('insert into docs values(?,?,?,?,?)',[(r['id'],r['case'],r['kind'],r['status'],pack(r)) for r in docs])
        self.db.execute('create index scope on docs(ticket,kind,status)')
        self.db.commit()
        self.vec=TfidfVectorizer(sublinear_tf=True)
        x=self.vec.fit_transform([pack(r) for r in docs])
        self.svd=TruncatedSVD(n_components=128,random_state=11)
        self.latent=normalize(self.svd.fit_transform(x))
        self.labels=np.array([r['case'] for r in docs])

    def sql(self,j):
        kinds=NEED[j.op]
        query="select body from docs where ticket=? and status='current' and kind in ("+','.join('?' for _ in kinds)+")"
        return [json.loads(r[0]) for r in self.db.execute(query,(j.case,*kinds))]

    def links(self,j,repair):
        ticket=json.loads(self.db.execute("select body from docs where ticket=? and kind='ticket'",(j.case,)).fetchone()[0])
        found=[]
        for kind in NEED[j.op]:
            keys=ticket['links'].get(kind,[])
            if not keys and repair: return self.sql(j)
            for key in keys:
                raw=self.db.execute('select body from docs where id=?',(key,)).fetchone()
                row=json.loads(raw[0]) if raw else None
                if row and (row['case'],row['kind'],row['status'])==(j.case,kind,'current'):
                    found.append(row)
                elif repair:
                    return self.sql(j)
        return found

    def retrieve(self,j,mode):
        if mode=='full': return self.docs
        if mode in ('lsa5','case5'):
            q=self.vec.transform([j.case+' '+QUESTIONS[j.op]])
            sims=self.latent@normalize(self.svd.transform(q))[0]
            if mode=='case5': sims[self.labels!=j.case]=-np.inf
            return [self.docs[i] for i in np.argsort(-sims,kind='stable')[:5]]
        if mode=='sql': return self.sql(j)
        if mode=='sql-small': return compact(self.sql(j))
        if mode in ('links','checked'): return compact(self.links(j,mode=='checked'))
        raise ValueError(mode)

def run():
    docs,jobs=build()
    idx=Index(docs)
    full=payload(docs)
    stats={mode:[] for mode in MODES}
    rng=random.Random(11)
    for job in jobs:
        for m in rng.sample(MODES,len(MODES)):
            rows=idx.retrieve(job,m)
            ctx=full if m=='full' else payload(rows)
            ids={r['id'] for r in rows}
            val=solve(job,rows)
            stats[m].append((val==job.gold,len(ids&job.evidence),len(ids),len(job.evidence),
                        val!=None and val!=job.gold,val is None and job.gold!=None,tokens(ctx),job.evidence<=ids))
    print('# Experiment 010 · Offline results\n')
    print(f'{len(docs):,} records, {len(jobs)} questions, {sum(j.gold is None for j in jobs)} expected abstentions. Context counts exclude the prompt and answer.\n')
    print('| Route | Correct | Precision | Recall | All evidence | Wrong values | False abstentions | Mean tokens |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for m in MODES:
        hit,tp,n,gold,wrong,miss,cost,covered=np.array(stats[m]).sum(0)
        print(f'| {m} | {hit}/400 | {tp/n:.2%} | {tp/gold:.2%} | {covered}/400 | {wrong} | {miss} | {cost/400:,.2f} |')
    print('\n## Local timing\n')
    print('Warm retrieval and JSON serialization in milliseconds. Three shuffled passes per route, 1,200 observations each. Excludes model calls, tokenization, index construction and network time.\n')
    print('| Route | Median ms | P95 ms |\n|---|---:|---:|')
    times={m:[] for m in MODES}
    for _ in range(3):
        rng.shuffle(jobs)
        for job in jobs:
            for m in rng.sample(MODES,len(MODES)):
                start=time.perf_counter_ns()
                payload(idx.retrieve(job,m))
                times[m].append((time.perf_counter_ns()-start)/1e6)
    for m,v in times.items():
        print(f'| {m} | {statistics.median(v):.4f} | {np.percentile(v,95):.4f} |')
    idx.db.close()

if __name__=='__main__': run()
