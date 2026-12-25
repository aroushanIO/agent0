from study import *
test,w=init(0);H=F[~test]
j=list(schedule('mix',0))[3]
g=step(w,j,H)
def expected(u):
 ps=probs(H@u[0]);pr=probs(F@u[1][j])
 s=np.exp(np.log(ps)@F.T);r=np.exp(np.log(pr)@F.T)
 return ((s@r)*(H@F.T/3)).sum()/48
rand=np.random.default_rng(9)
for i in range(5):
 d=rand.normal(size=w.shape)
 assert abs((expected(w+d*1e-5)-expected(w-d*1e-5))/2e-5-(g*d).sum())<1e-7
print('Gradient check passed')
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==30
with open('summary.csv','w') as f:
 out=csv.writer(f);out.writerow(['mode','measure','mean','minimum','maximum'])
 for mode,k in zip(modes,[1,5,40]):
  data=[r for r in rows if r['mode']==mode]
  assert sorted(int(r['seed']) for r in data)==list(range(10))
  for row in data:
   seed=int(row['seed'])
   z=np.load(f'{mode}{seed}.npz')
   seen=z['seen']
   assert (seen.sum(0)==400).all() and (seen.sum(1)==400).all() and (seen[seen>0]==400//k).all()
   assert np.array_equal(z['test'],init(seed)[0])
   assert np.allclose(evaluate(z['weights'],seen,z['test']),[float(v) for v in list(row.values())[2:]])
  for key in list(data[0])[2:]:
   a=np.array([float(r[key]) for r in data])
   out.writerow([mode,key,a.mean(),a.min(),a.max()])
