"""Replay each provider's selected-field results through a fresh Agent0 pool."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lab6'))
from evolve import Adapter,pair
from a0 import Host
from workload import batch,oracle
from routing import project
from score import load

RULES={'^1':pair('sales.daily.net','s','$'),'^2':pair('inventory.stock.available','l','$'),
       '^3':pair('users.active.weekly','n','$'),'^4':pair('sales.daily.net','h','$'),
       '^5':pair('inventory.stock.available','s','$')}

def replay(provider):
    traces=load()
    with TemporaryDirectory() as folder:
        adapter=Adapter(Path(folder)/'dictionary')
        host=Host(folder)
        sender=host.join('sender')
        worker=host.join(provider)
        def send(session,line):
            reply=session.send(line)
            if not reply['ok']:
                raise ValueError(reply['error'])
            return reply['data']
        passed=0
        for b in range(4):
            if b==0: adapter.install(1,dict(list(RULES.items())[:3]))
            if b==2: adapter.install(2,RULES)
            rows,ops=batch(b)
            answers=json.loads(traces['routed'+str(b)][provider]['answer'])
            for row,k,target,answer,expected in zip(rows,ops,project(b),answers,oracle(b),strict=True):
                n,net,stock,active=row
                obj={'sales':{'daily':{'net':net}},'inventory':{'stock':{'available':stock}},
                     'users':{'active':{'weekly':active}}}
                send(sender,f'+ a{n} '+json.dumps(obj))
                for cmd in adapter.expand(f'^{k} {n}',1 if b<2 else 2):
                    send(sender,cmd)
                claim=send(worker,f'! t{n}')
                data=send(worker,'? '+claim['source'])['value']
                op={'s':'sum','n':'count','l':'min','h':'max'}[claim['instruction']]
                if [n,op,data]!=target or answer!=expected:
                    raise ValueError('projection or answer mismatch')
                send(worker,f'= t{n} {claim["ticket"]} r{n} {answer}')
                if send(sender,f'? r{n}')['value']!=expected:
                    raise ValueError('readback mismatch')
                passed+=1
        return passed

if __name__=='__main__':
    for name in ('g','c'):
        print(name,replay(name))
