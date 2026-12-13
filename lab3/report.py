"""Render the observer report after running bench.py."""
from bench import CONFIGS,N
from evolve import run,TEST,GRID
import numpy as np

def repeat_cost(rows):
    # Offline replay on reliable directed links, one saved code per link.
    last={}
    cost=0
    for t,(i,j,_,a,b,*_) in enumerate(rows):
        if t==1800:
            last={k:v for k,v in last.items() if 3 not in k}
        word=(a,b)
        cost += 1 if last.get((i,j))==word else 5
        last[i,j]=word
    return cost/len(rows)

def report():
    print("# Experiment 004 · Observer report\n")
    print("20 matched seeds per row. Equal weighting of each eligible target and ordered pair at checkpoints. Uniform random guessing scores 6.25%.\n")
    print("## Can agents interpret unseen pairs?\n")
    print("After 2,400 exchanges with 64 examples of memory per listener. The last columns describe individual agent dictionaries at episode 3,000 in the matched clean runs.\n")
    print("| Learner | Training pairs | Held out | Perfect held-out worlds | Mean words | Systematic dictionaries |")
    print("|---|---:|---:|---:|---:|---:|")
    data={}
    for name,size in CONFIGS:
        with np.load(f'{name}{size}.npz') as f:
            x,y,z=f['x'],f['y'],f['z']
        data[name,size]=(x,y,z)
        if size==64:
            print(f"| {name} | {x[:,6,2].mean():.2%} | {x[:,6,3].mean():.2%} | {(x[:,6,3]==1).sum()}/{N} | {y[:,0].mean():.2f} | {y[:,1].mean():.2%} |")
    print("\n## Turnover and interference\n")
    print("Newcomer columns probe both directions with the replacement on training pairs. Delivery measures actual success over the last 600 exchanges. Final probes on training pairs use clean messages after noisy or clean training.\n")
    print("| Learner | Memory | Arrival | +100 | +600 | Noisy delivery | After noise | Clean control |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for (k,b),(x,y,z) in data.items():
        print(f"| {k} | {b} | {x[:,4,4].mean():.2%} | {x[:,5,4].mean():.2%} | {x[:,6,4].mean():.2%} | {y[:,2].mean():.2%} | {x[:,7,2].mean():.2%} | {y[:,3].mean():.2%} |")
    x,y,z=data['distinct',64]
    print("\n## Adaptation of the distinct learner with 64 examples\n")
    for idx in [1,2,3]:
        print(f"- After {[900,1000,1800][idx-1]} exchanges, accuracy on the six expansion pairs was {x[:,idx,1].mean():.2%}.")
    cost=np.mean([repeat_cost(r) for r in z])
    print(f"\nReplaying the first 2,400 reliable exchanges with a one-word repeat cache cost {cost:.3f} bits per message, saving {1-cost/4:.2%} against four raw bits. First-try accuracy was {z[:,:,-1].mean():.2%}. Feedback labels and transport headers are excluded.\n")
    worlds=[run(i,'distinct',64,noise=0)[2] for i in range(N)]
    words=np.array([[a.words@[4,1] for a in p] for p in worlds])
    decode=np.array([[a.decode for a in p] for p in worlds])
    cross=np.mean([decode[j][:,words[i]]==np.arange(16) for i in range(N) for j in range(N) if i!=j])
    print(f"At the clean endpoint, pairing every sender with readers from different seeds gave {cross:.2%} across all 16 meanings. These comparisons reuse the same worlds.\n")
    print("## Dictionary of agent 0 in world 0\n")
    print("Rows vary the first attribute and columns vary the second. Bold entries were never training targets.\n")
    print("| | 0 | 1 | 2 | 3 |\n|---|---|---|---|---|")
    for i,row in enumerate(words[0,0].reshape(4,4)):
        marks=[str(v//4)+str(v%4) for v in row]
        marks[i]='**'+marks[i]+'**'
        print(f"| {i} | "+" | ".join(marks)+" |")
    print("\n## Seed audit for the distinct learner, memory 64\n")
    print("| Seed | Held out at 2400 | Newcomer +100 | Noisy delivery |\n|---|---:|---:|---:|")
    for i in range(N):
        print(f"| {i} | {x[i,6,3]:.2%} | {x[i,5,4]:.2%} | {y[i,2]:.2%} |")

if __name__=='__main__':
    report()
