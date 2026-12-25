from concurrent.futures import ProcessPoolExecutor
import numpy as np
from evolve import run,GRID

CONFIGS=[('table',64),('unique',64),('additive',64),('distinct',64),('structured',64),('distinct',16),('distinct',256),('structured',16),('structured',256)]
N=20

def trial(args):
    name,size,seed=args
    log,rows,pop=run(seed,name,size)
    # Count distinct messages and check whether each position depends on just one attribute.
    clean,_,agents=run(seed,name,size,noise=0)
    def systematic(a):
        m=a.words.reshape(4,4,2)
        return any((m[:,:,j]==m[:,:1,j]).all() and (m[:,:,1-j]==m[:1,:,1-j]).all()
                   and len(set(map(tuple,a.words)))==16 for j in [0,1])
    stats=[np.mean([len(set(map(tuple,a.words))) for a in agents]),
           np.mean([systematic(a) for a in agents]),rows[2400:,-1].mean(),clean['3000'][2]]
    return np.array(list(log.values())),np.array(stats),rows[:2400].astype(np.uint8)

if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        for k,b in CONFIGS:
            data=list(pool.map(trial,[(k,b,i) for i in range(N)]))
            x,y,z=map(np.array,zip(*data))
            print(k,b,x.mean(0).round(2),y.mean(0).round(2),flush=True)
            np.savez(f'{k}{b}.npz',x=x,y=y,z=z)
