from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from statistics import mean
import json
from evolve import Registry,pair,tokens,require
from a0 import Host, calculate

FAMILIES=[
    ('sales.daily.net','s'),('users.active.weekly','n'),('inventory.stock.available','l'),
    ('delivery.minutes.elapsed','h'),('energy.daily.kwh','s'),('support.open.cases','n'),
    ('orders.line.quantity','s'),('billing.charges.cents','h'),('traffic.hourly.visits','l')]
MODES=['base','fixed','evolving']
CHARGES=['requests','base','onboarding','proposals','validation','updates']

def tasks(seed,profile):
    rng=Random(seed)
    for n in range(1,3001):
        phase=(n-1)//1000 if profile=='shift' else 0
        path,op=rng.choice(FAMILIES[phase*3:phase*3+3])
        if profile=='unique' or rng.random()<.15:
            path=f'custom.field{n}.values'
        i,j=rng.sample(range(6),2)
        values=[rng.randrange(1,101) for _ in range(5)]
        yield n,i,j,path,op,values

def execute(session,commands):
    result=[]
    for line in commands:
        reply=session.send(line)
        if not reply['ok']:
            raise RuntimeError((line,reply))
        result.append(reply['data'])
    return result

def trial(work,mode,folder=None):
    reg=Registry(mode,folder/'clients' if folder else None)
    active=[f'p{i}' for i in range(6)]
    for a in active: reg.join(a)
    checkpoints=[]
    for n,i,j,path,op,values in work:
        if n in (751,1501,2251):
            slot=n//750-1
            del reg.agents[active[slot]]
            active[slot]=f'new{slot}'
            reg.join(active[slot])
        p,w=active[i],active[j]
        payload=values
        for key in reversed(path.split('.')):
            payload={key:payload}
        put=f'+ a{n} '+json.dumps(payload,separators=(',',':'))
        original=pair(path,op,n)
        wire=reg.encode(p,original,n)
        expanded=reg.agents[p].expand(wire[0],reg.version) if len(wire)==1 else wire
        require(expanded==original,'lossy')
        result={'s':sum(values),'n':len(values),'l':min(values),'h':max(values)}[op]
        worker=('*',f'! t{n}',f'? v{n}',f'= t{n} 1 r{n} {result}')
        finish=(f'# t{n}',f'? r{n}')
        reg.cost['requests']+=sum(tokens(line) for line in (put,*wire,*worker,*finish))
        if folder:
            if (n-1)%100==0:
                host=Host(folder/f'pool{n}')
            pub,agent=host.join(p),host.join(w)
            execute(pub,(put,*expanded))
            jobs=execute(agent,['*'])[0]
            require(jobs==[f't{n}'],'discovery')
            claim=execute(agent,['! '+jobs[0]])[0]
            inputs=execute(agent,['? '+claim['source']])[0]['value']
            actual=calculate(agent.codec.ops[claim['instruction']],inputs)
            require(actual==result and claim['ticket']==1,'wrong_result')
            execute(agent,[worker[-1]])
            state,memory=execute(pub,finish)
            require(state['result']==f'r{n}' and memory['value']==result,'readback')
            reg.cost['verified']+=1
        if n%100==0 and n<3000:
            reg.update(n)
        if n in (1000,2000,3000):
            checkpoints.append((n,reg.cost['uses'],len(reg.rules),sum(reg.cost[k] for k in CHARGES)))
    return reg,checkpoints

def report():
    print('# Experiment 007 · Cost of a changing dictionary\n')
    print('Mean tokens over 20 seeds, each with 3,000 tasks, six active adapters and three replacements. Each row includes nine base dictionary copies. Net savings compare against base in the same workload.\n')
    print('| Workload | Policy | Requests | Base copies | Onboarding | Proposals + checks | Updates | Total | Savings | Uses |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for profile in ['shift','stable','unique']:
        rows={mode:[] for mode in MODES}
        for seed in range(20):
            work=list(tasks(seed,profile))
            for mode in MODES:
                reg,_=trial(work,mode)
                rows[mode].append(reg.cost)
        for mode in MODES:
            avg=lambda k:mean(r[k] for r in rows[mode])
            total=sum(avg(k) for k in CHARGES)
            if mode=='base': base=total
            print(f"| {profile} | {mode} | {avg('requests'):,.1f} | {avg('base'):,} | {avg('onboarding'):,.1f} | {avg('proposals')+avg('validation'):,.1f} | {avg('updates'):,.1f} | {total:,.1f} | {1-total/base:.2%} | {avg('uses'):,.1f} |")
    print('\n## Seed 0 · shifting demand\n')
    reg,checkpoints=trial(tasks(0,'shift'),'evolving')
    print('| Tasks | Cumulative uses | Active rules | Tokens so far |\n|---:|---:|---:|---:|')
    for cp in checkpoints: print('| '+' | '.join(map(str,cp))+' |')
    print('\n| After task | Event | ID | First request | Second request |\n|---:|---|---|---|---|')
    for n,event,key,a,b in reg.events:
        print(f'| {n} | {event} | `{key}` | `{a}` | `{b}` |')

if __name__=='__main__':
    import sys
    if '--verify' in sys.argv:
        with TemporaryDirectory() as tmp:
            reg,_=trial(tasks(0,'shift'),'evolving',Path(tmp))
            print(reg.cost)
    else:
        report()
