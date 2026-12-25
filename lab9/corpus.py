"""Synthetic cases. Labels come from generation variables, never from the retriever."""
import random
from dataclasses import dataclass

FIELDS={'invoice':('billed',),'ledger':('paid',),'decision':('limit',),'chat':('requested',)}
NEED={'bill':('invoice',),'request':('chat',),'balance':('invoice','ledger'),'allow':('invoice','ledger','decision')}
QUESTIONS={'bill':'What is the current invoiced amount?', 'request':'What refund amount did the customer request?',
           'balance':'How much was paid above the current bill?', 'allow':'How much of the overpayment is eligible for refund after applying the authorized limit?'}
@dataclass
class Job:
    case:str
    op:str
    gold:int|None
    evidence:set
    issue:str

def build(seed=910):
    rng=random.Random(seed)
    ids=iter(rng.sample(range(10000,99999),1000))
    docs=[]; jobs=[]
    cases=rng.sample(range(1000,9999),100)
    for i,c in enumerate(cases):
        case=f'C{c}'
        issue=['missing','conflict','broken'][i%10] if i%10<3 else 'clean'
        bill=rng.randint(80,700)
        paid=bill+rng.randint(12,160)
        cap=rng.randint(20,110)
        request=rng.randint(50,220)
        refs={}
        def add(kind,status,note,**values):
            key='D'+str(next(ids))
            docs.append(dict(id=key,case=case,kind=kind,status=status,**values,note=note))
            if status=='current':
                refs.setdefault(kind,[]).append(key)
            return key
        add('invoice','expired','Original invoice before service correction. Retained for audit.',billed=bill+23)
        inv=add('invoice','current','Finance has posted the corrected invoice for this order.',billed=bill)
        add('chat','current',f'Customer message: I requested a refund of {request} dollars. Please confirm.',requested=request)
        add('decision','current','Prior agent decision. Supervisor approved the refund ceiling.',limit=cap)
        add('decision','current' if issue=='conflict' else 'expired','Agent memo on the maximum allowable credit.',limit=cap+15)
        add('ledger','draft' if issue=='missing' else 'current','Settlement entry for money received from the customer.',paid=paid)
        draft=add('ledger','draft','Provisional payment estimate, awaiting reconciliation.',paid=paid+31)
        add('chat','expired','Earlier message requesting a different refund amount.',requested=request+9)
        add('order','current','Delivery completed. Order estimate before adjustments.',estimate=bill+7)
        links={k:list(v) for k,v in refs.items()}
        if issue=='broken':
            links['ledger']=[draft]
        add('ticket','current','Support ticket links to billing, payment and resolution records.',links=links)
        labels={'bill':bill,'request':request,'balance':None if issue=='missing' else paid-bill,
                'allow':None if issue in ('missing','conflict') else min(cap,paid-bill)}
        for op,fields in NEED.items():
            jobs.append(Job(case,op,labels[op],{key for f in fields for key in refs.get(f,[])},issue))
    rng.shuffle(docs)
    rng.shuffle(jobs)
    return docs,jobs

def solve(job,rows):
    values={}
    for kind in NEED[job.op]:
        options={r[FIELDS[kind][0]] for r in rows if r['case']==job.case and r['kind']==kind and r['status']=='current'}
        if len(options)!=1:
            return None
        values[kind]=options.pop()
    if job.op=='request': return values['chat']
    if job.op=='bill': return values['invoice']
    extra=max(0,values['ledger']-values['invoice'])
    return extra if job.op=='balance' else min(extra,values['decision'])
