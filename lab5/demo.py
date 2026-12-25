from tempfile import mkdtemp
from a0 import Host,calculate

def exchange(host,number,op,values,verbose=False):
    publisher=host.join('publisher')
    log=[]
    def send(agent,line):
        response=agent.send(line)
        if not response['ok']:
            raise RuntimeError((line,response))
        log.append(line)
        if verbose:
            print(agent.actor,line,'→',response['data'])
        return response['data']
    a,t,r=f'a{number}',f't{number}',f'r{number}'
    send(publisher,f'+ {a} {values}')
    send(publisher,f'@ {t} {a} {op}')
    worker=host.join(f'worker-{number}')
    job=send(worker,'*')[0]
    claim=send(worker,'! '+job)
    inputs=send(worker,'? '+claim['source'])['value']
    result=calculate(worker.codec.ops[claim['instruction']],inputs)
    send(worker,f'= {job} {claim["ticket"]} {r} {result}')
    state=send(publisher,'# '+t)
    value=send(publisher,'? '+state['result'])['value']
    return value,log

if __name__=='__main__':
    host=Host(mkdtemp(prefix='agent0-'))
    print('Local workspace',host.root)
    print('Dictionary SHA-256',host.digest)
    exchange(host,1,'s',[8,13,21],True)
