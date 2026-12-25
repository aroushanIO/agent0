from study import *
def load(seed):
 z=np.load(f'mix{seed}.npz')
 s,r=[probs(F@u).reshape(50,64,3,4).argmax(3)@[16,4,1] for u in z['weights']]
 return s,r,z['test']
pop=[load(i) for i in range(10)]
with open('transfer.csv','w') as f:
 out=csv.writer(f);out.writerow(['sender_population','receiver_population','shared_training_targets','correct','trials','accuracy'])
 for i,(s,_,a) in enumerate(pop):
  for j,(_,r,b) in enumerate(pop):
   if i==j:continue
   ids=np.where(~a & ~b)[0]
   hits=(r[:,s[:,ids]]==ids)
   out.writerow([i,j,len(ids),hits.sum(),hits.size,hits.mean()])
