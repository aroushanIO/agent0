import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,csv,itertools
from collections import Counter
X=np.array(list(itertools.product(range(4),repeat=3)))
F=np.eye(4)[X].reshape(64,12)
P=list(itertools.permutations(range(3)))
def probabilities(w):
 z=(F@w).reshape(64,3,4)
 e=np.exp(z-z.max(2,keepdims=True))
 return (e/e.sum(2,keepdims=True)).reshape(64,12)
def forward(w):
 p=probabilities(w)
 return p,np.exp(np.log(p)@F.T)
def gradient(p,mass):
 return F.T@(mass@F-mass.sum(1,keepdims=True)*p)
def train(seed,partial):
 rng=np.random.default_rng(21000+seed)
 a,b,c=[rng.permutation(4) for _ in range(3)]
 test=(a[X[:,0]]+b[X[:,1]]+c[X[:,2]])%4==0
 assert test.sum()==16 and all(len(set(map(tuple,X[~test][:,ij])))==16 for ij in itertools.combinations(range(3),2))
 w=rng.normal(0,.1,(2,12,12));m=np.zeros_like(w);v=m.copy()
 reward=(F@F.T)/3 if partial else np.eye(64)
 for t in range(1,401):
  ps,s=forward(w[0]);pr,r=forward(w[1])
  s[test]=0
  g=np.array([gradient(ps,s*(reward@r.T)),gradient(pr,r*(s.T@reward))])/48
  m=.9*m+.1*g;v=.999*v+.001*g*g
  w+=.05*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
  if t==40:
   strength=np.linalg.norm(w.reshape(2,3,4,3,4),axis=(2,4))
   mask=np.repeat(np.repeat(strength==strength.max(axis=1,keepdims=True),4,axis=1),4,axis=2)
  if t>=40:w*=mask
 return test,w
def greedy(w):
 return probabilities(w).reshape(64,3,4).argmax(2)@[16,4,1]
def measure(seed,models,partial,out,detail):
 test,w=models[seed];s,r=map(greedy,w)
 idx=np.where(test)[0];pred=r[s]
 correct=pred==np.arange(64)
 cross=greedy(models[(seed+1)%len(models)][1][1])[s]
 shuffled=np.array([r[X[s][:,order]@[16,4,1]] for order in P[1:]])
 # A factorized bijection requires three distinct roles, each encoded by a permutation.
 links=[]
 for pos in range(3):
  for role in range(3):
   sets=[set(X[s[X[:,role]==k],pos]) for k in range(4)]
   if all(len(z)==1 for z in sets) and len(set.union(*sets))==4:links.append((pos,role))
 order=''.join(str(role+1) for pos,role in links) if len(set(j for i,j in links))==3 else '-'
 name='partial' if partial else 'binary'
 out.writerow([name,seed,correct[~test].sum(),correct[test].sum(),(shuffled[:,test]==idx).sum(),(cross[test]==idx).sum(),len(set(s)),order])
 for i in idx:detail.writerow([name,seed,i,''.join('ABCD'[k] for k in X[s[i]]),pred[i],int(correct[i])])
if __name__=='__main__':
 with open('sparse_pairs.csv','w') as a,open('sparse_predictions.csv','w') as b:
  out,detail=map(csv.writer,(a,b))
  out.writerow('reward seed train test permuted stranger messages order'.split())
  detail.writerow('reward seed target message prediction correct'.split())
  for partial in (False,True):
   models=[train(seed,partial) for seed in range(100)]
   np.savez_compressed(('partial' if partial else 'binary')+'_sparse.npz',weights=np.array([w for mask,w in models]),test=np.array([mask for mask,w in models]))
   for seed in range(len(models)):measure(seed,models,partial,out,detail)
