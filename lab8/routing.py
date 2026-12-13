"""Additional live arm: resolve the requested field in the adapter before calling a worker."""
from workload import batch,RULES,FIELDS,oracle,compact


def project(b):
    rows,ops=batch(b)
    return [[r[0],RULES[k-1][1],r[FIELDS.index(RULES[k-1][0])+1]] for r,k in zip(rows,ops)]

def routed_prompt(b):
    return ('Synthetic work batch. No tools. Each job is [ID,operation,integer array]. '
            'Apply the operation to its array. Count means array length including duplicates. '
            'Return only a plain code block containing a compact JSON array of 25 integer results in job order. No IDs or prose.\nJobs:\n'+compact(project(b)))

def check(b):
    ops={'min':min,'max':max,'sum':sum,'count':len}
    return [ops[k](xs) for _,k,xs in project(b)]==oracle(b)

if __name__=='__main__':
    from score import count,score,load
    if not all(check(b) for b in range(4)):
        raise ValueError('projection changed a job')
    records=score(load())
    current=sum(r['inp'] for r in records if r['mode']=='persist')/2
    reduced=sum(count(routed_prompt(b)) for b in range(4))
    print(f'Projected input tokens per 100 jobs: {reduced} vs {current:.0f} ({1-reduced/current:.2%} fewer)')
