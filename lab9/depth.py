"""Sweep retrieval depth on the same cases. No tuning on a held-out set."""
from benchmark import build,Index,QUESTIONS,normalize,np,payload,tokens,solve

def sweep():
    docs,jobs=build()
    idx=Index(docs)
    q=idx.vec.transform([j.case+' '+QUESTIONS[j.op] for j in jobs])
    sims=normalize(idx.svd.transform(q))@idx.latent.T
    print('## Sensitivity to retrieval depth\n')
    print('Case-filtered latent semantic ranking. Each ticket has ten records.\n')
    print('| Documents | Correct | Wrong values | False abstentions | Mean tokens |\n|---:|---:|---:|---:|---:|')
    for k in [1,2,3,4,5,6,7,8,9,10]:
        hit=wrong=miss=cost=0
        for row,j in zip(sims,jobs):
            indices=np.flatnonzero(idx.labels==j.case)
            chosen=indices[np.argsort(-row[indices],kind='stable')[:k]]
            rows=[docs[i] for i in chosen]
            val=solve(j,rows)
            hit+=val==j.gold
            wrong+=val!=j.gold and val is not None
            miss+=val!=j.gold and val is None
            cost+=tokens(payload(rows))
        print(f'| {k} | {hit}/400 | {wrong} | {miss} | {cost/400:.2f} |')
    idx.db.close()

if __name__=='__main__': sweep()
