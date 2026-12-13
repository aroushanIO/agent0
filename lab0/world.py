"""A one-cell signaling game. Requires Python 3.10+ and NumPy."""
import numpy as np

N, K, V = 4, 8, 16  # agents, possible targets, cell states including blank
BATCH = 128
STEPS = (0, 100, 500, 1000, 2000, 4000)

def policy(logits):
    p = np.exp(logits - logits.max(axis=-1,keepdims=True))
    return p / p.sum(axis=-1,keepdims=True)

def sample(rng, p):
    return (p.cumsum(axis=1) < rng.random((len(p),1))).sum(axis=1)

class Agent:
    def __init__(self):
        self.write = np.zeros((K,V))
        self.read = np.zeros((V,K))

def encounter(rng, writer, reader, blocked):
    # Each row is an independent encounter. Only one cell crosses the boundary.
    target = rng.integers(K,size=BATCH)
    send = policy(writer.write)
    mark = sample(rng,send[target])
    cell = np.zeros(BATCH,dtype=int)
    if not blocked:
        cell[:] = mark
    receive = policy(reader.read)
    guess = sample(rng,receive[cell])
    reward = (guess == target).astype(float)
    # REINFORCE with a fixed chance baseline. Neither learner gets the other's table.
    for weights,probs,obs,act in [(writer.write,send,target,mark),
                                   (reader.read,receive,cell,guess)]:
        delta = np.bincount(obs*probs.shape[1]+act, weights=reward-1/K,
                            minlength=probs.size).reshape(probs.shape)
        weights += (delta - probs*delta.sum(axis=1,keepdims=True)) * (4/BATCH)
    return int(reward.sum())

def observe(agents,blocked=False,others=None):
    # Exact expected success under uniform targets and all ordered distinct pairs.
    send = np.array([policy(a.write) for a in agents])
    if blocked:
        send.fill(0)
        send[:,:,0] = 1
    read = np.array([policy(a.read) for a in (agents if others is None else others)])
    pairs = [(s,r) for i,s in enumerate(send) for j,r in enumerate(read) if i!=j]
    accuracy = np.mean([np.trace(s@r)/K for s,r in pairs])
    # Independent marks with the same marginal frequencies, no target information.
    shuffled = np.mean([np.mean(s.mean(axis=0)@r) for s,r in pairs])
    mapping = send.mean(axis=0)
    marginal = mapping.mean(axis=0)
    ratio = np.divide(mapping,marginal,out=np.ones_like(mapping),where=marginal>0)
    bits = (mapping*np.log2(np.maximum(ratio,1e-300))).sum()/K
    return dict(accuracy=float(accuracy), shuffled=float(shuffled), bits=float(bits),
                marks=mapping.argmax(axis=1).tolist(), blank=float(marginal[0]),
                confidence=mapping.max(axis=1).tolist())

def train(seed,blocked=False):
    rng = np.random.default_rng(seed)
    agents = [Agent() for _ in range(N)]
    log = {0:observe(agents,blocked)}
    successes = 0
    for t in range(1,STEPS[-1]+1):
        i,j = rng.choice(N,2,replace=False)
        successes += encounter(rng,agents[i],agents[j],blocked)
        if t in STEPS:
            log[t] = observe(agents,blocked)
            log[t]["cumulative"] = successes/(t*BATCH)
    return agents, log

def report():
    global V
    print("# Observer log\n")
    print("Each row averages five isolated worlds. Columns show expected accuracy after the indicated number of encounters. The last column counts actual successes across training.\n")
    print("| Fixed bits |", " | ".join(str(t*BATCH) for t in STEPS), "| Whole run |")
    print("|---|"+"---|"*(len(STEPS)+1))
    for V in (4,8,16):
        runs = [train(seed) for seed in range(5)]
        logs = [log for _,log in runs]
        scores = [np.mean([log[t]["accuracy"] for log in logs]) for t in STEPS]
        cumulative = np.mean([log[STEPS[-1]]["cumulative"] for log in logs])
        print("|",V.bit_length()-1,"|"," | ".join(f"{v:.2%}" for v in scores+[cumulative]),"|")
    print("\n## Four-bit worlds\n")
    print("Each column T0–T7 is a private target. Entries show the most likely emitted cell value in hexadecimal, pooled across writers. Zero means leaving the cell blank. MI measures mutual information in bits between the target and the emitted value.\n")
    print("| Seed | Accuracy | MI | T0 | T1 | T2 | T3 | T4 | T5 | T6 | T7 |")
    print("|---|"+"---|"*10)
    for i, log in enumerate(logs):
        row = log[STEPS[-1]]
        print(f"| {i} | {row['accuracy']:.2%} | {row['bits']:.3f} |"," | ".join(f"{v:X}" for v in row["marks"]),"|")
    print("\n## How a mark gains meaning\n")
    print("Seed 0, target T2. The observer reads the learned distributions without communicating with either agent. Ties at initialization have no preferred mark.\n")
    print("| Encounters | Most likely mark | Probability | MI across all targets |")
    print("|---|---|---|---|")
    for t,row in logs[0].items():
        mark = format(row["marks"][2],"X") if t else "tie"
        print(f"| {t*BATCH} | {mark} | {row['confidence'][2]:.2%} | {row['bits']:.3f} |")
    cross = [observe(a,others=b)["accuracy"] for i,(a,_) in enumerate(runs)
             for j,(b,_) in enumerate(runs) if i!=j]
    blocked = train(0,True)[1][STEPS[-1]]
    shuffled = np.mean([log[STEPS[-1]]["shuffled"] for log in logs])
    print("\n## Controls\n")
    print(f"- Channel held blank throughout training and evaluation, seed 0 — {blocked['accuracy']:.2%}.")
    print(f"- Marks independent of target, preserving writer frequencies — {shuffled:.2%}.")
    print(f"- Writers paired with readers from other worlds — {np.mean(cross):.2%} across 20 ordered world pairs, excluding same-index agents. These comparisons reuse five worlds.")
    print("- A predefined three-bit binary code can represent all eight targets perfectly from the first encounter. It requires agreement in advance.")

if __name__ == "__main__":
    report()
