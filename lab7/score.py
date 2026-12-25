"""Score the two-way, eight-job browser pilot offline."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lab6'))
from evolve import tokens,Adapter,pair
from a0 import Host

HERE=Path(__file__).parent
FORMAT={'english':'English','json':'JSON','a0':'A0/1','m1':'A0/1 + M1'}
PATHS=['sales.daily.net','inventory.stock.available','users.active.weekly']
# Independent reference for the eight jobs, in dispatch order.
TASKS=[(41,0,'s'),(52,1,'l'),(63,2,'n'),(74,0,'h'),(85,2,'n'),(96,0,'s'),(107,1,'l'),(118,1,'s')]
OPS={'s':('sum',sum),'n':('count',len),'l':('minimum',min),'h':('maximum',max)}
def load():
    return json.loads((HERE/'traces.json').read_text())

def data(raw):
    return {int(i):list(map(json.loads,fields)) for i,*fields in
            (line.split() for line in raw.splitlines())}

def reference(rows):
    return {str(i):OPS[op][1](rows[i][p]) for i,p,op in TASKS}

def check(ok):
    if not ok: raise ValueError('trace mismatch')

def commands(fmt,text):
    expected=[cmd for i,p,op in TASKS for cmd in pair(PATHS[p],op,i)]
    if fmt=='english':
        lines=text.splitlines()
        check(len(lines)==len(TASKS))
        for line,(i,p,op) in zip(lines,TASKS):
            check(f'Record {i}:' in line and PATHS[p] in line and OPS[op][0] in line.lower())
        return expected
    if fmt=='json':
        check(json.loads(text)==[dict(id=i,path=PATHS[p],op=OPS[op][0]) for i,p,op in TASKS])
        return expected
    adapter=Adapter()
    rules={}
    for line in (HERE.parent/'lab6/language.md').read_text().splitlines():
        if line.startswith('^'):
            name,body=line.split(' ',1)
            rules[name]=tuple(body.split(' ; '))
    adapter.install(1,rules)
    out=[]
    for line in text.splitlines():
        if fmt=='m1' and line.startswith('^'):
            out.extend(adapter.expand(line,1))
        else:
            out.append(line)
    check(out==expected)
    return out

def block(record):
    check(record['done'] and len(record['blocks'])==1)
    return record['blocks'][0]

def replay(rows,cmds,answers):
    with TemporaryDirectory() as folder:
        host=Host(folder)
        publisher,worker=host.join('publisher'),host.join('worker')
        for i,arrays in rows.items():
            obj={}
            for path,values in zip(PATHS,arrays):
                a,b,c=path.split('.')
                obj[a]={b:{c:values}}
            check(publisher.send(f'+ a{i} '+json.dumps(obj))['ok'])
        for cmd in cmds:
            check(publisher.send(cmd)['ok'])
        passed=0
        for i,_,_ in TASKS:
            claim=worker.send(f'! t{i}')['data']
            v=answers.get(str(i))
            if type(v) is int and worker.send(f'= t{i} {claim["ticket"]} r{i} {v}')['ok']:
                passed+=1
        return passed

def score(trace):
    rows=data(trace['rows'])
    expected=reference(rows)
    records=[]
    for fmt in FORMAT:
        for src,dst in [('g','c'),('c','g')]:
            handoff=block(trace['dispatch'][fmt][src])
            question=trace['worker_prompts'][fmt][dst]
            check(question.endswith('Handoff:\n'+handoff) and trace['rows'] in question)
            response=trace['answers'][fmt][dst]
            answer=block(response)
            values=json.loads(answer)
            passed=sum(type(values.get(k)) is int and v==values[k] for k,v in expected.items())
            check(passed==replay(rows,commands(fmt,handoff),values))
            lengths=list(map(tokens,[trace['dispatch_prompts'][fmt],handoff,question,answer]))
            records.append((fmt,src,passed,*lengths,sum(lengths),response['elapsed']))
    return records

def report(records):
    print('# Experiment 008 · Cross-provider results\n')
    print('Scores and visible text counts are recomputed from [the synthetic traces](traces.json). Provider billing and internal reasoning tokens are unavailable.\n')
    print('| Format | Correct | Mean handoff | Mean visible total | Change vs English | Mean worker wait |')
    print('|---|---:|---:|---:|---:|---:|')
    base=mean(r[7] for r in records if r[0]=='english')
    for f,name in FORMAT.items():
        rs=[r for r in records if r[0]==f]
        total=mean(r[7] for r in rs)
        print(f'| {name} | {sum(r[2] for r in rs)}/16 | {mean(r[4] for r in rs):.1f} | {total:.1f} | {total/base-1:+.2%} | {mean(r[8] for r in rs)/1000:.2f} s |')
    print('\n## Each direction\n')
    print('| Format | Sender → receiver | Correct | Dispatch input | Handoff | Worker input | Worker output | Total | Worker ms |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for f,src,hits,*values in records:
        route='Gemini → Claude' if src=='g' else 'Claude → Gemini'
        print(f'| {FORMAT[f]} | {route} | {hits}/8 | '+' | '.join(map(str,values))+' |')
    print('\nThe worker input includes the original handoff. The total counts it once on output and once on receipt. Times measure the worker UI only. See [method and limitations](README.md).')

if __name__=='__main__':
    report(score(load()))
