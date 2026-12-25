"""Deterministic agent tasks. No API access needed."""
import json
from random import Random

RULES=[('net','sum'),('stock','min'),('active','count'),('net','max'),('stock','sum')]
FIELDS=['net','stock','active']
MODES=['json','repeat','persist']
NAMES={'json':'JSON tuples','repeat':'M1 repeated','persist':'M1 persistent','new':'M1 newcomer'}
def compact(x):
    return json.dumps(x,separators=(',',':'))

def batch(b):
    rng=Random(9200+b)
    ids=list(range(b*25+1,b*25+26))
    ops=([1,2,3]*9)[:25] if b<2 else [1,2,3,4,5]*5
    rng.shuffle(ops)
    rows=[[i]+[[rng.randint(-15,39) for _ in range(rng.randint(2,5))] for _ in FIELDS] for i in ids]
    return rows,ops

def oracle(b):
    rows,ops=batch(b)
    out=[]
    for row,k in zip(rows,ops):
        field,op=RULES[k-1]
        out.append({'sum':sum,'min':min,'count':len,'max':max}[op](row[1+FIELDS.index(field)]))
    return out

def prompt(mode,b):
    rows,ops=batch(b)
    intro=("Synthetic work batch. No tools. Each data row is [ID,net,stock,active] with three integer arrays. "
           "Apply the requested operation to its field. Count means array length including duplicates. "
           "Return only a plain code block containing a compact JSON array of 25 integer results in job order. No IDs or prose.\n")
    if mode=='json':
        legend='Jobs are [ID,field,operation].\n'
        jobs=compact([[r[0],*RULES[k-1]] for r,k in zip(rows,ops)])
    else:
        legend='M1: ^code ID. ^1 sum net, ^2 min stock, ^3 count active.\n'
        if b>=2:
            legend+='M2 adds ^4 max net, ^5 sum stock. Keep the previous meanings.\n'
        if mode=='persist' and b:
            legend='M2 adds ^4 max net, ^5 sum stock. Keep the previous meanings.\n' if b==2 else ''
        jobs='\n'.join(f'^{k} {r[0]}' for r,k in zip(rows,ops))
    return intro+legend+'Data:\n'+compact(rows)+'\nJobs:\n'+jobs

if __name__=='__main__':
    print(json.dumps({m:[prompt(m,b) for b in range(4)] for m in MODES}))
