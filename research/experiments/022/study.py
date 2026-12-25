import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,itertools,csv
X=np.array(list(itertools.product(range(4),repeat=3)))
F=np.eye(4)[X].reshape(64,12)
I=np.arange(50)
modes=['fixed','circle','mix']
def probs(z):
 q=z.reshape(50,-1,3,4)
 e=np.exp(q-q.max(-1,keepdims=True))
 return (e/e.sum(-1,keepdims=True)).reshape(50,-1,12)
def init(seed):
 rng=np.random.default_rng(22000+seed)
 a,b,c=[rng.permutation(4) for _ in range(3)]
 test=(a[X[:,0]]+b[X[:,1]]+c[X[:,2]])%4==0
 return test,rng.normal(0,.1,(2,50,12,12))
def schedule(mode,seed):
 rng=np.random.default_rng(90000+seed)
 k={'fixed':1,'circle':5,'mix':40}[mode]
 for i in range(400//k):
  for j in rng.permutation(k):
   yield (I+j+10*int(j>=36))%50 if mode!='circle' else I//5*5+(I+j)%5
def step(w,j,H):
 ps=probs(H@w[0]);pr=probs(F@w[1][j])
 s=np.exp(np.log(ps)@F.T)
 # Expected matched fields for each target and message.
 mass=s*(H@pr.transpose(0,2,1))
 gs=H.T@(mass@F-mass.sum(2,keepdims=True)*ps)
 gain=s.transpose(0,2,1)@H
 # Softmax derivative grouped by field
 base=(gain*pr).reshape(50,64,3,4).sum(3,keepdims=True)
 gr=F.T@(pr*(gain-np.repeat(base,4,axis=3).reshape(50,64,12)))
 return np.array([gs,gr[np.argsort(j)]])/144
def train(seed,mode):
 test,w=init(seed);H=F[~test];m=np.zeros_like(w);v=m.copy()
 seen=np.zeros((50,50),int)
 for t,j in enumerate(schedule(mode,seed),1):
  seen[I,j]+=1
  g=step(w,j,H)
  m=.9*m+.1*g;v=.999*v+.001*g*g
  w+=.05*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
 return w,seen,test
def evaluate(w,seen,test):
 s,r=[probs(F@u).reshape(50,64,3,4).argmax(3)@[16,4,1] for u in w]
 stranger=np.isin((I[None,:]-I[:,None])%50,np.arange(36,46))
 assert not seen[stranger].any() and stranger.sum()==500
 y=r[I[None,:,None],s[:,None,:]]
 ok=y==np.arange(64)
 result=[ok[mask][:,cols].mean() for mask in (seen>0,stranger) for cols in (~test,test)]
 modal=np.array([np.bincount(a,minlength=64).max() for a in s.T])/50
 strict=0
 for messages in s:
  links=set()
  for pos in range(3):
   for role in range(3):
    z=X[messages,pos]
    if len(set(z))==4 and all(len(set(z[X[:,role]==a]))==1 for a in range(4)):links.add(role)
  strict+=len(links)==3
 result.extend([modal[~test].mean(),modal[test].mean(),strict])
 return result
if __name__=='__main__':
 with open('results.csv','w') as f:
  out=csv.writer(f);out.writerow('seed mode known_train known_test new_train new_test consensus_train consensus_test strict_senders'.split())
  for seed in range(10):
   for mode in modes:
    w,seen,test=train(seed,mode)
    np.savez_compressed(f'{mode}{seed}.npz',weights=w,seen=seen,test=test)
    out.writerow([seed,mode,*evaluate(w,seen,test)]);f.flush()
