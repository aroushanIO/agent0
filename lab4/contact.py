"""Contact among three initially isolated populations. Run from lab4."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lab3'))
from evolve import Agent, TRAIN, TEST, GRID
from copy import deepcopy
from itertools import permutations
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import json

CHECKS=(0,60,240,600,1200,3000,6000)
MODES=('frozen','mix','listen','relay','unpaired')
I,J=np.array(list(permutations(range(12),2))).T
CROSS=I//4!=J//4
SEEDS=20

def settle(seed):
    streams=np.random.SeedSequence(seed).spawn(5)
    pop=[]
    for stream in streams[:3]:
        rng=np.random.default_rng(stream)
        group=[Agent(rng,'distinct',64) for _ in range(4)]
        for _ in range(1800):
            i,j=rng.choice(4,2,replace=False)
            t=rng.choice(TRAIN)
            group[j].learn(t,group[i].words[t])
        pop.extend(group)
    rng=np.random.default_rng(streams[3])
    k=rng.integers(len(I),size=CHECKS[-1])
    schedule=np.column_stack([I[k],J[k],rng.choice(TRAIN,size=len(k))])
    return pop,schedule,streams[4]

def lexicons(pop):
    return np.array([a.words@[4,1] for a in pop])

class Contact:
    def __init__(self,pop,mode,stream):
        self.pop=deepcopy(pop)
        self.origin=lexicons(pop)
        self.mode=mode
        self.banks={}
        self.rng=np.random.default_rng(stream)
        self.bits=self.hits=self.attempts=self.examples=0

    def decoder(self,i,j):
        # Return a vector mapping each incoming word to the destination's guess.
        dest=self.pop[j]
        if i//4!=j//4:
            if self.mode=='listen':
                bank=self.banks.get((j,i//4))
                if bank is not None:
                    return bank.decode
            if self.mode in ('relay','unpaired'):
                bank=self.banks.get((i//4,j//4))
                if bank is not None:
                    return dest.decode[bank.words@[4,1]]
        return dest.decode

    def visit(self,i,j,t):
        msg=self.pop[i].words[t].copy()
        word=int(msg@[4,1])
        foreign=i//4!=j//4
        correct=self.decoder(i,j)[word]==t
        if foreign:
            self.attempts+=1
            self.hits+=int(correct)
            # Native utterance, plus one translated utterance for relay.
            self.bits+=8 if self.mode in ('relay','unpaired') else 4
        if self.mode=='mix':
            self.pop[j].learn(t,msg)
        if foreign and self.mode in ('listen','relay','unpaired'):
            hearing=self.mode=='listen'
            key=(j,i//4) if hearing else (i//4,j//4)
            if key not in self.banks:
                self.banks[key]=Agent(self.rng,'distinct',32 if hearing else 64)
            if hearing:
                self.banks[key].learn(t,msg)
            else:
                # Aligned demonstration: destination speaker names the same object.
                # The relay gets two utterances, never the semantic target index.
                other=t if self.mode=='relay' else self.rng.choice(TRAIN)
                self.banks[key].learn(word,self.pop[j].words[other])
        if foreign and self.mode!='frozen':
            self.examples+=1
            self.bits+=4 # target label or paired destination utterance

    def probe(self):
        codes=lexicons(self.pop)
        dec=np.array([self.decoder(i,j) for i,j in zip(I,J)])
        hit=dec[np.arange(len(I))[:,None],codes[I]]==np.arange(16)
        all_foreign=np.array([hit[CROSS & (J==j)] for j in range(12)])
        return dict(cross=float(hit[CROSS].mean()),seen=float(hit[CROSS][:,TRAIN].mean()),
                    novel=float(hit[CROSS][:,TEST].mean()),home=float(hit[~CROSS].mean()),
                    retained=float((codes==self.origin).mean()),
                    dialects=len(set(map(tuple,codes))),
                    perfect_destinations=int((all_foreign.all(axis=(1,2))).sum()),
                    hits=self.hits,attempts=self.attempts,bits=self.bits,
                    examples=self.examples)

def trial(seed):
    pop,schedule,stream=settle(seed)
    result={'initial':lexicons(pop).tolist()}
    for mode in MODES:
        sim=Contact(pop,mode,stream)
        log=[sim.probe()]
        for n,(i,j,t) in enumerate(schedule,1):
            sim.visit(i,j,t)
            if n in CHECKS:
                log.append(sim.probe())
        result[mode]=log
        if mode=='mix':
            result['merged']=lexicons(sim.pop).tolist()
        if mode=='relay':
            result['translation']=(sim.banks[0,1].words@[4,1]).tolist()
    return result

if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        runs=list(pool.map(trial,range(SEEDS)))
    Path('runs.json').write_text(json.dumps(runs))
