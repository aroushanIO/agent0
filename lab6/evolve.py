"""Experimental A0/1 macro layer with bounded, evidence-backed updates."""
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import re
import sys
import tiktoken
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lab5'))
from a0 import Codec, SOURCE, require

TOKENIZER=tiktoken.get_encoding('o200k_base')
BASE=SOURCE.read_text(encoding='utf8')
CODEC=Codec(BASE)
HEADER="""# Extension M1
Use ^id number to expand the following approved pairs. Replace $ with the decimal number. Execute in order and stop at the first error. Never reuse retired IDs. If unavailable, send the original A0/1 commands.
"""
@lru_cache(maxsize=130000)
def tokens(text):
    return len(TOKENIZER.encode_ordinary(text))

def pair(path,op,n):
    return (f'. a{n} {path} v{n}',f'@ t{n} v{n} {op}')

def infer(lines,n):
    # Only generalize the typed name arguments, never literal data.
    first,second=lines
    path=first.split()[2]
    op=second.split()[-1]
    require(lines==pair(path,op,n),'not_a_pair')
    return pair(path,op,'$')

def validate(template):
    require(isinstance(template,tuple) and len(template)==2,'shape')
    first,second=template
    require(re.fullmatch(r'\. a\$ [A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)* v\$',first)
            and re.fullmatch(r'@ t\$ v\$ [snlh]',second),'unsafe_macro')
    for n in ('0','987654321'):
        for line in template:
            cmd=line.replace('$',n)
            require(CODEC.compress(CODEC.expand(cmd))==cmd,'bad_roundtrip')

def rules_text(version,rules):
    return f'v{version}\n'+''.join(f'{key} {a} ; {b}\n' for key,(a,b) in rules.items())

class Adapter:
    def __init__(self,folder=None):
        self.version=-1
        self.folder=folder

    def install(self,version,rules):
        require(version>self.version,'old_version')
        for key,t in rules.items():
            require(re.fullmatch(r'\^[1-9][0-9]*',key),'bad_id')
            validate(t)
        self.rules=rules.copy()
        self.version=version
        if self.folder:
            self.folder.mkdir(parents=True,exist_ok=True)
            self.snapshot=BASE+'\n'+HEADER+rules_text(version,rules)
            (self.folder/'language.md').write_text(self.snapshot,encoding='utf8')

    def expand(self,line,version):
        require(self.version==version,'stale_dictionary')
        if self.folder:
            file=self.folder/'language.md'
            require(file.is_file() and file.read_text(encoding='utf8')==self.snapshot,'dictionary_mismatch')
        m=re.fullmatch(r'(\^[1-9][0-9]*) ([0-9]{1,9})',line)
        require(m and m[1] in self.rules,'unknown_macro')
        return tuple(s.replace('$',m[2]) for s in self.rules[m[1]])

class Registry:
    def __init__(self,mode,root=None):
        self.mode,self.root=mode,root
        self.agents={}
        self.rules={}
        self.serial=self.version=0
        self.cost=Counter()
        self.events=[]
        self.local=defaultdict(Counter)
        self.tallies=Counter()
        self.cool=Counter()
        self.evidence=defaultdict(set)
        self.retired=set()

    def join(self,who):
        a=Adapter(self.root/who if self.root else None)
        a.install(self.version,self.rules)
        self.agents[who]=a
        self.cost['base']+=tokens(BASE)
        if self.mode!='base':
            self.cost['onboarding']+=tokens(HEADER)+tokens(rules_text(self.version,self.rules))

    def encode(self,who,lines,n):
        if self.mode=='base':
            return lines
        t=infer(lines,n)
        if self.mode!='fixed' or n<=300:
            self.local[who][t]+=1
            self.tallies[t]+=1
            self.evidence[t].add(who)
        for key,rule in self.rules.items():
            if rule==t:
                call=f'{key} {n}'
                require(self.agents[who].expand(call,self.version)==lines,'semantic_mismatch')
                self.cost['uses']+=1
                return (call,)
        return lines

    def update(self,step):
        if self.mode=='base' or (self.mode=='fixed' and step>300):
            return
        before=self.rules.copy()
        # Retire after two consecutive 100-task windows without demand.
        for k,t in before.items():
            self.cool[k]=0 if self.tallies[t] else self.cool[k]+1
            if self.cool[k]>=2:
                del self.rules[k]
                self.retired.add(k)
                self.events.append((step,'retire',k,*t))
        # Two independent proposers must have observed the exact workflow at least three times each.
        for t,count in self.tallies.most_common():
            if t in self.rules.values() or len(self.rules)>=8:
                continue
            voters=sorted(w for w in self.evidence[t] if self.local[w][t]>=3)
            if len(voters)<2:
                continue
            validate(t)
            key=f'^{self.serial+1}'
            proposal='propose '+' ; '.join(t)
            self.cost['proposals']+=sum(tokens(w+' '+proposal) for w in voters[:2])
            self.cost['validation']+=tokens('check '+key+' 0 987654321')+tokens('ok '+key)
            gain=sum(tokens(s.replace('$','101')) for s in t)-tokens(key+' 101')
            # Separate, conservative one-window payback estimate from realized accounting.
            if count*gain < len(self.agents)*tokens(rules_text(self.version+1,{key:t}))+2*tokens(proposal):
                self.events.append((step,'decline',key,*t))
                continue
            self.serial+=1
            self.rules[key]=t
            self.events.append((step,'add',key,*t))
        if before!=self.rules:
            self.version+=1
            for agent in self.agents.values():
                agent.install(self.version,self.rules)
                self.cost['updates']+=tokens(rules_text(self.version,self.rules))
        self.local.clear()
        self.evidence.clear()
        self.tallies.clear()
