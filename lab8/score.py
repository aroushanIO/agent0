"""Score captured worker responses. No external model calls."""
from statistics import mean,median
from pathlib import Path
from workload import MODES as BASIC,NAMES as LABELS,prompt,oracle
from routing import routed_prompt
MODES=BASIC+['routed']
NAMES=dict(LABELS,routed='Selected field')
import json
import tiktoken

HERE=Path(__file__).parent
ENC=tiktoken.get_encoding('o200k_base')
SERVICES={'g':'Gemini','c':'Claude'}

def count(s):
    return len(ENC.encode_ordinary(s))

def load():
    return json.loads((HERE/'traces.json').read_text())

def grade(text,b):
    values=json.loads(text)
    if type(values)!=list or len(values)!=25 or any(type(v)!=int for v in values):
        raise ValueError('expected 25 integers')
    return sum(x==y for x,y in zip(values,oracle(b)))

def score(traces):
    records=[]
    for provider in SERVICES:
        for mode in [*MODES,'new']:
            seen=0
            for b in ([3] if mode=='new' else range(4)):
                r=traces[mode+str(b)][provider]
                if r['n']<(1 if mode=='new' else b+1):
                    raise ValueError('unexpected code block count')
                q=routed_prompt(b) if mode=="routed" else prompt(mode,b)
                answer=r['answer']
                inp,out=count(q),count(answer)
                records.append(dict(provider=provider,mode=mode,b=b,hits=grade(answer,b),
                    inp=inp,out=out,jobs=count(q.split('Jobs:\n')[1]),ms=r['ms'],
                    visible=inp+out,replayed=seen+inp+out))
                seen+=inp+out
    return records

def report(rows):
    def select(m,s=None):
        return [r for r in rows if r['mode']==m and (s is None or s==r['provider'])]
    def total(rs,k):
        return sum(r[k] for r in rs)
    print('# Experiment 009 · Retaining a dictionary\n')
    print('Two providers, four consecutive batches of 25 jobs per main thread. Text counts below average the total for a 100-job thread across both providers. Worker times pool eight browser observations per main condition.\n')
    print('| Condition | Correct | Job list only | Input | Output | Visible total | Tokens / correct | Full replay | Median wait per batch |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for m in MODES:
        rs=select(m)
        avg=lambda k:total(rs,k)/2
        print(f"| {NAMES[m]} | {total(rs,'hits')}/200 | {avg('jobs'):.0f} | {avg('inp'):.0f} | {avg('out'):.0f} | {avg('visible'):.0f} | {total(rs,'visible')/total(rs,'hits'):.2f} | {avg('replayed'):.0f} | {median(r['ms'] for r in rs)/1000:.2f} s |")
    print('\nJob list only excludes the shared data and instructions. Visible total counts new user text and answer payloads once. Full replay additionally counts every earlier prompt and answer once at each subsequent turn in that thread. Neither is a billing receipt.\n')
    print('Selected field combines data and jobs in one list. Its job list column includes the selected arrays. Two Gemini replies showed extra collapsed code controls, excluded from answer text counts.\n')
    for other in ['json','repeat']:
        print(f"Compared with {NAMES[other]}, persistence reduced the following modeled counts.\n")
        for name,k in [('Job list','jobs'),('Visible total','visible'),('Full replay','replayed')]:
            print(f"- {name} by {1-total(select('persist'),k)/total(select(other),k):.2%}")
        print()
    for m in ['json','persist']:
        decrease=1-total(select('routed'),'visible')/total(select(m),'visible')
        wins=sum(x['ms']<y['ms'] for x,y in zip(select('routed'),select(m)))
        print(f"Selected field vs {NAMES[m]} used {decrease:.2%} fewer visible tokens and finished sooner in {wins}/8 matched observations.\n")
    print('## Timing by provider\n')
    print('| Service | Format | Correct | Median wait | Mean wait | Total wait |')
    print('|---|---|---:|---:|---:|---:|')
    for s,name in SERVICES.items():
        for m in NAMES:
            rs=select(m,s)
            times=[r['ms']/1000 for r in rs]
            print(f"| {name} | {NAMES[m]} | {total(rs,'hits')}/{25*len(rs)} | {median(times):.2f} s | {mean(times):.2f} s | {sum(times):.2f} s |")
    print('\n## Dynamic update and onboarding\n')
    print('| Persistent checkpoint | Correct | Mean new input tokens |')
    print('|---|---:|---:|')
    for i,label in enumerate(['Initial dictionary','No reminder','Two new definitions','No reminder','Fresh thread with all definitions']):
        rs=select('new') if i==4 else [r for r in select('persist') if r['b']==i]
        print(f"| {label} | {total(rs,'hits')}/50 | {mean(r['inp'] for r in rs):.0f} |")
    print('\n## Matched timing comparisons\n')
    for m in ['json','repeat']:
        pairs=list(zip(select('persist'),select(m)))
        print(f"- Persistent finished sooner than {NAMES[m]} in {sum(x['ms']<y['ms'] for x,y in pairs)}/{len(pairs)} provider and batch pairs.")
    print('\nElapsed times include UI overhead. The sample cannot establish a speed advantage. [Method and limitations](README.md)')

if __name__=='__main__':
    report(score(load()))
