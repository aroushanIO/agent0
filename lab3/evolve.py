"""Online naming game. Four local learners, no shared parameter updates."""
from itertools import permutations
import numpy as np
from scipy.optimize import linear_sum_assignment

PAIRS = np.array(list(permutations(range(4),2)))
GRID = np.array(list(np.ndindex(4,4)))
TRAIN = np.flatnonzero(GRID[:,0]!=GRID[:,1])
TEST = np.flatnonzero(GRID[:,0]==GRID[:,1])
OLD = TRAIN[(GRID[TRAIN]<3).all(1)]
NEW = np.setdiff1d(TRAIN,OLD)
PERMS = np.array(list(permutations(range(4))))
EYE = np.eye(4)
X = EYE[GRID].reshape(16,8)
# How strongly should private initial choices survive ties?
PRIOR = .001

class Agent:
    def __init__(self, rng, kind, capacity):
        self.kind = kind
        self.mem = np.zeros((capacity,3),dtype=int)
        self.i = 0
        self.counts = np.zeros((16,2,4))
        self.prior = rng.random((16,2,4))*PRIOR
        self.bias = rng.random((2,2,24))*PRIOR
        self.tie = rng.random(16)*PRIOR
        self.fit()

    def fit(self):
        if self.kind in ('table','unique'):
            score = self.counts+self.prior
        elif self.kind in ('additive','distinct'):
            # Both output slots can depend on either or both attributes.
            y = self.counts.reshape(16,8)
            n = self.counts[:,0].sum(1)
            weights = np.linalg.solve(X.T@(n[:,None]*X)+.1*np.eye(8),X.T@y)
            score = (X@weights).reshape(16,2,4)+self.prior
        else:
            # A structured prior: search both orders and all bijections locally.
            m = (X.T@self.counts.reshape(16,8)).reshape(2,4,2,4)
            scores = m[:,np.arange(4),:,PERMS].sum(axis=1).transpose(1,2,0)+self.bias
            best = scores.max(axis=2)
            order = int(best[0,1]+best[1,0]>best[0,0]+best[1,1])
            ids = scores.argmax(axis=2)
            score = EYE[np.column_stack([PERMS[ids[j^order,j],GRID[:,j^order]] for j in range(2)])]
        self.words = score.argmax(axis=2)
        if self.kind in ('distinct','unique'):
            # Local assignment prevents distinct targets sharing a word, with no slot ordering rule.
            utility=score[:,0,GRID[:,0]]+score[:,1,GRID[:,1]]
            self.words=GRID[linear_sum_assignment(utility,maximize=True)[1]]
        # Nearest preferred word, with a private tie break. Never exclude novel meanings.
        self.decode = ((self.words[:,None,:]==GRID).sum(axis=2)+self.tie[:,None]).argmax(axis=0)

    def learn(self,target,msg):
        row = self.mem[self.i%len(self.mem)]
        if self.i>=len(self.mem):
            self.counts[row[0],0,row[1]]-=1
            self.counts[row[0],1,row[2]]-=1
        row[:]=target,msg[0],msg[1]
        self.counts[target,0,msg[0]]+=1
        self.counts[target,1,msg[1]]+=1
        self.i+=1
        self.fit()

def probe(pop):
    codes=np.array([a.words@[4,1] for a in pop])
    dec=np.array([a.decode for a in pop])
    i,j=PAIRS.T
    correct=dec[j[:,None],codes[i]]==np.arange(16)
    return [correct[:,idx].mean() for idx in (OLD,NEW,TRAIN,TEST)]+[correct[(i==3)|(j==3)][:,TRAIN].mean()]

def run(seed,kind='structured',capacity=64,noise=.1):
    rng,init,channel = map(np.random.default_rng,np.random.SeedSequence(seed).spawn(3))
    pop = [Agent(init,kind,capacity) for _ in range(4)]
    log = {'start':probe(pop)}
    rows=[]
    for t in range(3000):
        if t==1800:
            pop[3]=Agent(init,kind,capacity)
            log['arrival']=probe(pop)
        i,j=PAIRS[rng.integers(12)]
        available = OLD if t<900 else TRAIN
        # 60% hot pair, 40% uniform exploration. Rotate hot pair every 300 episodes.
        hot = available[(t//300*5)%len(available)]
        target = hot if rng.random()<.6 else rng.choice(available)
        msg=pop[i].words[target].copy()
        sent=msg.copy()
        if 2400<=t and channel.random()<noise:
            msg[channel.integers(2)] ^= channel.integers(1,4)
        guess=pop[j].decode[msg[0]*4+msg[1]]
        rows.append((i,j,target,*sent,*msg,int(guess==target)))
        # Ground truth revealed only after guessing, including on corrupted examples.
        pop[j].learn(target,msg)
        if t+1 in (900,1000,1800,1900,2400,3000):
            log[str(t+1)]=probe(pop)
    return log,np.array(rows),pop
