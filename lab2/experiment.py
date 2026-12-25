"""Experiment 003. Learning a vocabulary and compressing its wire representation."""
from itertools import permutations
from random import Random
from math import exp, log2
from heapq import heapify, heappop, heappush

WORDS = ('left','right','up','down','open','close','wait','stop')
FIXED = tuple(f'{i:03b}' for i in range(8))
SKEW = (45,20,12,8,6,4,3,2)
UNIFORM = (1,)*8
PAIRS = tuple(permutations(range(4),2))
SEEDS = range(20)

def huffman(weights):
    heap = [(w,(i,)) for i,w in enumerate(weights)]
    heapify(heap)
    code = ['']*8
    while len(heap)>1:
        a,u = heappop(heap)
        b,v = heappop(heap)
        for i in u: code[i]='0'+code[i]
        for i in v: code[i]='1'+code[i]
        heappush(heap,(a+b,u+v))
    return tuple(code)

def mutate(code,rng):
    out = list(code)
    if rng.random()<.5:
        i,j = rng.sample(range(8),2)
        out[i],out[j] = out[j],out[i]
    else:
        # Collapse sibling leaves and split a different leaf. Preserve prefix freedom.
        i = rng.choice([k for k,x in enumerate(code) if x.endswith('0') and x[:-1]+'1' in code])
        j = code.index(code[i][:-1]+'1')
        k = rng.choice([l for l in range(8) if l not in (i,j)])
        out[i],out[j],out[k] = code[i][:-1],code[k]+'0',code[k]+'1'
    return tuple(out)

def cost(code,weights):
    return sum(w*len(x) for w,x in zip(weights,code))/sum(weights)

def evaluate(agents,code,weights):
    # One exact stratified batch per ordered pair. Each agent inverts its private lexicon.
    hit=bits=0
    decoders=[{code[m]:target for target,m in enumerate(a)} for a in agents]
    for i,j in PAIRS:
        for target,n in enumerate(weights):
            mark=agents[i][target]
            guess=decoders[j][code[mark]]
            hit+=n*(guess==target)
            bits+=n*len(code[mark])
    return hit,bits,len(PAIRS)*sum(weights)

def train(seed,weights):
    rng=Random(seed)
    agents=[rng.sample(range(8),8) for _ in range(4)]
    code=FIXED
    scores=[]
    def play(a,c,w):
        h,b,n=evaluate(a,c,w)
        scores.append((h,b,n))
        return (100*h-b)/n
    # Balanced curriculum to let rare meanings participate in convention formation.
    score=play(agents,code,UNIFORM)
    initial=scores[0][0]/scores[0][2]
    for t in range(600):
        if score==97: break
        a=[row[:] for row in agents]
        row=rng.choice(a)
        i,j=rng.sample(range(8),2)
        row[i],row[j]=row[j],row[i]
        candidate=play(a,code,UNIFORM)
        temp=max(.02,2*(1-t/450))
        if candidate>=score or rng.random()<exp((candidate-score)/temp):
            agents,score=a,candidate
    alignment=len(scores)
    # Shared codec proposals are applied to every participant, including receivers.
    score=play(agents,code,weights)
    best=(score,code)
    for t in range(400):
        c=mutate(code,rng)
        candidate=play(agents,c,weights)
        temp=max(.001,.12*(1-t/350))
        if candidate>=score or rng.random()<exp((candidate-score)/temp):
            score,code=candidate,c
        if candidate>best[0]: best=(candidate,c)
    code=best[1]
    h,b,n=evaluate(agents,code,weights)
    return dict(accuracy=h/n,bits=b/n,initial=initial,training_bits=sum(r[1] for r in scores),
                attempts=sum(r[2] for r in scores),alignment=alignment,
                correct=sum(r[0] for r in scores),agents=agents,code=code,
                example=tuple(code[k] for k in agents[0]))
