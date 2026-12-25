"""Two visits to a grove. No messages or shared policy parameters."""
import numpy as np

N, B = 4, 128
CHECKS = (0, 250, 500, 1000, 2000, 4000)
# Four trees, one naturally bare. Two underground springs, one flows at dusk.
START = 15 ^ (1 << np.arange(4))
# 0 rest, 1..4 pick a tree, 5..6 dig at a spring
TREE = np.array([0,1,2,4,8,0,0])
PRICE = np.array([0,.16,.12,.08,.04,0,0])

def step(mask, action, spring, dusk):
    picked = (mask & TREE[action]) != 0
    hit = dusk & (action == 5 + spring)
    return mask & ~TREE[action], picked * PRICE[action] + hit, hit

def policy(z):
    p = np.exp(z-z.max(axis=-1,keepdims=True))
    return p / p.sum(axis=-1,keepdims=True)

def choose(rng,p):
    return (p.cumsum(axis=1)<rng.random((len(p),1))).sum(axis=1)

def update(table, p, obs, action, reward):
    counts = np.bincount(obs*7+action,weights=reward-reward.mean(),
                         minlength=table.size).reshape(table.shape)
    table += (5/B)*(counts-p*counts.sum(axis=1,keepdims=True))

def train(seed, mode="team"):
    rng = np.random.default_rng(seed)
    # Independent policies. Dawn sees a location cue and trees. Dusk sees only trees.
    tables = np.zeros((N,24,7))
    log = {0:observe(tables,mode)}
    for t in range(1,CHECKS[-1]+1):
        i,j = rng.choice(N,2,replace=False)
        x = rng.integers(8,size=B)
        start, spring = START[x//2], x%2
        pi = policy(tables[i])
        a = choose(rng,pi[x])
        final,fruit,_ = step(start,a,spring,False)
        obs = 8 + (start if mode=="restore" else final)
        pj = policy(tables[j])
        b = choose(rng,pj[obs])
        _,evening,_ = step(obs-8,b,spring,True)
        total = fruit+evening
        update(tables[i],pi,x,a,fruit if mode=="private" else total)
        update(tables[j],pj,obs,b,evening if mode=="private" else total)
        if t in CHECKS:
            log[t] = observe(tables,mode)
    return tables, log

def observe(tables,mode="team",disturbance=0):
    # Exact expectation over both private cues, four initial groves and 12 pairs.
    p = policy(tables)
    x = np.arange(8)[:,None]
    start, spring = START[x//2],x%2
    final,fruit,_ = step(start,np.arange(7),spring,False)
    visible = np.broadcast_to(start,final.shape) if mode=="restore" else final
    visible = visible & ~disturbance
    _,evening,hit = step(visible[:,:,None],np.arange(7),spring[:,:,None],True)
    rows = []
    for i in range(N):
        first = p[i,:8]
        # Redraw dawn action from same agent and grove with an independent cue.
        shuffled = np.repeat(first.reshape(4,2,7).mean(axis=1),2,axis=0)
        for j in range(N):
            if i==j:
                continue
            second = p[j,8+visible]
            success = (second*hit).sum(axis=2)
            reward = (second*evening).sum(axis=2)+fruit
            rows.append([(weights*metric).sum(axis=1).mean() for weights,metric in
                         [(first,success),(shuffled,success),(first,fruit),(first,reward)]])
    return np.mean(rows,axis=0)

def report():
    worlds = {mode:[train(seed,mode) for seed in range(5)]
              for mode in ("team","private","restore")}
    print("# Grove observer log\n")
    print("Five seeds per condition. Each seed has four agents and 512,000 two-visit episodes. Scores are exact expectations under the learned policies averaged across seeds.\n")
    print("| Training condition | Spring found | Cue shuffled | Dawn fruit | Team return |")
    print("|---|---:|---:|---:|---:|")
    for mode,runs in worlds.items():
        hit,shuf,fruit,total = np.mean([log[CHECKS[-1]] for _,log in runs],axis=0)
        print(f"| {mode} | {hit:.2%} | {shuf:.2%} | {fruit:.4f} | {total:.4f} |")
    print("\n## Development under shared rewards\n")
    print("| Episodes | Spring found | Cue shuffled | Dawn fruit | Team return |")
    print("|---:|---:|---:|---:|---:|")
    runs = worlds["team"]
    for t in CHECKS:
        hit,shuf,fruit,total = np.mean([log[t] for _,log in runs],axis=0)
        print(f"| {t*B} | {hit:.2%} | {shuf:.2%} | {fruit:.4f} | {total:.4f} |")
    print("\n## One intervention in each world\n")
    print("Start with tree A bare. For each private cue, identify the most likely resulting scene across dawn agents. Then impose that scene on dusk agents and measure their digging choices. Only the visible trees vary. The last column averages over all initial conditions.\n")
    print("| Seed | Flowing spring | Bare at dusk | Scene probability | Dig left | Dig right | Overall success |")
    print("|---|---|---|---:|---:|---:|---:|")
    for seed,(tables,log) in enumerate(runs):
        p = policy(tables).mean(axis=0)
        for k,label in enumerate(["Left","Right"]):
            dist = np.bincount(START[0] & ~TREE,weights=p[k],minlength=16)
            mask = dist.argmax()
            bare = "".join(name for i,name in enumerate("ABCD") if not mask & (1<<i))
            left,right = p[8+mask,5:7]
            print(f"| {seed} | {label} | {bare} | {dist[mask]:.2%} | {left:.2%} | {right:.2%} | {log[CHECKS[-1]][0]:.2%} |")

    print("\n## Unseen disturbance after training\n")
    print("Each extra visitor attempts to harvest one uniformly random tree, with replacement. A bare tree stays bare. Policies remain frozen.\n")
    print("| Extra visitors | Spring found |")
    print("|---:|---:|")
    distribution = np.zeros(16)
    distribution[0] = 1
    for visitors in range(6):
        score = sum(prob*np.mean([observe(p,disturbance=m)[0] for p,_ in runs])
                    for m,prob in enumerate(distribution) if prob)
        print(f"| {visitors} | {score:.2%} |")
        next_dist = np.zeros_like(distribution)
        for m,prob in enumerate(distribution):
            for bit in (1,2,4,8):
                next_dist[m|bit] += prob/4
        distribution = next_dist

if __name__=="__main__":
    report()
