from study import *
from pathlib import Path
for kind in ['binary','partial']:
 for prefix in ['','sparse_']:
  path=kind+('_sparse' if prefix else '')+'.npz'
  z=np.load(path)
  rows=[a for a in csv.DictReader(open(prefix+'pairs.csv')) if a['reward']==kind]
  assert len(rows)==100
  for row,w,mask in zip(rows,z['weights'],z['test']):
   s,r=map(greedy,w)
   y=r[s]==np.arange(64)
   assert y[mask].sum()==int(row['test']) and y[~mask].sum()==int(row['train'])
   if row['order']!='-':
    assert len(set(s))==64
  print(path,'verified')
rng=np.random.default_rng(4)
w=rng.normal(0,.2,(2,12,12))
for reward in (np.eye(64),F@F.T/3):
 def loss(u):
  return np.sum((forward(u[0])[1][:48]@forward(u[1])[1])*reward[:48])/48
 ps,s=forward(w[0]);pr,r=forward(w[1]);s[48:]=0
 g=np.array([gradient(ps,s*(reward@r.T)),gradient(pr,r*(s.T@reward))])/48
 for _ in range(10):
  d=rng.normal(size=w.shape)
  assert abs((loss(w+d*1e-5)-loss(w-d*1e-5))/2e-5-(g*d).sum())<1e-8
print('gradients verified')
