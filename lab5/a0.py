"""A0/1 local host and adapter. Only expose Session.send to model clients."""
import hashlib
import json
import re
import sys
from pathlib import Path

# Keep the repository root local to this import. It also contains demo.py and experiment.py.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import pool
finally:
    sys.path.pop(0)

SOURCE=Path(__file__).with_name('language.md')
OPS={'sum':sum,'count':len,'minimum':min,'maximum':max}
# Independent host fixtures. A copy that changes the mapping must fail admission.
VECTORS=[
    ('+ a [8,13,21]','PUT a [8,13,21]'),('? a','GET a'),('~ a','LIST a'),
    ('. a x.y b','EXTRACT a x.y AS b'),('*','OPEN'),('! t','TAKE t'),
    ('= t 1 r 42','DONE t 1 AS r 42'),('# t','CHECK t')
]+[(f'@ t a {c}',f'POST t USING a "{op}"') for c,op in zip('snlh',OPS)]

def require(ok,error):
    if not ok:
        raise ValueError(error)

def parse(text):
    return json.loads(text.split('```json\n',1)[1].split('\n```',1)[0])

def validate(operation,values):
    require(operation in OPS,'operation')
    require(isinstance(values,list) and values and all(type(x) is int for x in values),'integer_array')

def calculate(operation,values):
    validate(operation,values)
    return OPS[operation](values)

class Codec:
    def __init__(self,text):
        self.spec=parse(text)
        self.ops=self.spec['operations']
        self.verbs=self.spec['verbs']
        self.reverse={v[0]:k for k,v in self.verbs.items()}
        require(self.spec['version']=='A0/1','version')
        for short,long in VECTORS:
            require(self.expand(short)==long and self.compress(long)==short,'handshake')

    def expand(self,line):
        require(isinstance(line,str) and len(line)<=8192 and '\n' not in line and '\r' not in line,'syntax')
        token,_,args=line.strip().partition(' ')
        require(token in self.verbs,'unknown_symbol')
        op,*fields=self.verbs[token]
        parts=args.split(' ',len(fields)-1) if args else []
        require(len(parts)==len(fields) and all(parts),'arity')
        for field,value in zip(fields,parts):
            if field in ('name','prefix','source','task','dest'):
                require(re.fullmatch(pool.NAME,value),'name')
            elif field=='operation':
                require(value in self.ops,'operation')
            elif field=='ticket':
                require(re.fullmatch(r'[1-9][0-9]{0,17}',value),'ticket')
            elif field=='path':
                require(re.fullmatch(r'[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*',value),'path')
            elif field=='json':
                pool.payload(value)
        if op=='POST':
            return f'POST {parts[0]} USING {parts[1]} '+json.dumps(self.ops[parts[2]])
        if op=='DONE':
            parts.insert(2,'AS')
        if op=='EXTRACT':
            parts.insert(2,'AS')
        return ' '.join([op]+parts)

    def compress(self,line):
        op,_,args=line.partition(' ')
        token=self.reverse[op]
        if op=='POST':
            task,_,src,raw=args.split(' ',3)
            code={v:k for k,v in self.ops.items()}[json.loads(raw)]
            return f'{token} {task} {src} {code}'
        if op in ('EXTRACT','DONE'):
            args=args.replace(' AS ',' ',1)
        return (token+' '+args).rstrip()

class Host:
    def __init__(self,folder):
        self.root=Path(folder)
        self.db=str(self.root/'team.db')
        self.canonical=SOURCE.read_bytes()
        self.digest=hashlib.sha256(self.canonical).hexdigest()
        self.codec=Codec(self.canonical.decode())

    def join(self,actor,refresh=False):
        require(re.fullmatch('[A-Za-z0-9_-]{1,64}',actor),'actor')
        path=self.root/'agents'/actor/'language.md'
        path.parent.mkdir(parents=True,exist_ok=True)
        if refresh or not path.exists():
            path.write_bytes(self.canonical)
        return Session(self,actor,path)

class Session:
    def __init__(self,host,actor,path):
        self.host,self.actor,self.path=host,actor,path
        require(self.current(),'dictionary_mismatch')
        self.codec=Codec(path.read_text(encoding='utf8'))

    def current(self):
        return self.path.is_file() and hashlib.sha256(self.path.read_bytes()).hexdigest()==self.host.digest

    def send(self,line):
        def call(command):
            reply=pool.run(self.host.db,self.actor,command)
            require(reply['ok'],reply.get('error'))
            return reply['data']
        try:
            require(self.current(),'dictionary_mismatch')
            command=self.codec.expand(line)
            op=command.split(' ',1)[0]
            if op=='POST':
                _,task,_,source,raw=command.split(' ',4)
                validate(json.loads(raw),call('GET '+source)['value'])
            if op=='DONE':
                _,task,ticket,_,dest,raw=command.split(' ',5)
                job=call('CHECK '+task)
                require(job['state']=='claimed' and job['owner']==self.actor
                        and job['ticket']==int(ticket),'invalid_claim')
                expected=calculate(job['instruction'],call('GET '+job['source'])['value'])
                value=pool.payload(raw)
                require(type(value) is int and value==expected,'incorrect_result')
            data=call(command)
            if op in ('TAKE','CHECK','POST','DONE'):
                data['instruction']={v:k for k,v in self.codec.ops.items()}.get(data['instruction'],'unsupported')
            return dict(ok=True,data=data)
        except ValueError as e:
            return dict(ok=False,error=str(e))

