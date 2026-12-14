"""Agent0 0.1. Python reference adapter. One profile per ordered session."""
import hashlib,json,sys
from pathlib import Path
profiles=json.loads(Path(__file__).with_name('profiles.json').read_text())
def pack(x):return json.dumps(x,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def need(ok):
 if not ok:raise ValueError('invalid')
def hello(name,book=None):
 ref=profiles[name]
 book=ref if book is None else book
 need(type(book)==list and sorted(book)==sorted(ref))
 return ['A0',hashlib.sha256(pack(['A0',1,name,book]).encode()).hexdigest()]
def compile_ops(name,ops,book=None):
 book=profiles[name] if book is None else book
 hello(name,book)
 return ''.join(str(book.index(op)) for op in ops)
def execute(name,book,code,x):
 need(type(code)==str and 1<=len(code)<=16 and all('0'<=d<='9' and int(d)<len(book) for d in code))
 ops=[book[int(d)] for d in code]
 if name=='triples':
  need(len(code)==3 and x is None)
  return [int(a) for a in ops]
 need(type(x)==list and len(x)<=256)
 if name=='numbers':
  need(all(type(v)==int and abs(v)<=1000000 for v in x))
  end={'sum':sum,'min':lambda a:min(a,default=0),'max':lambda a:max(a,default=0),'count':len}
  f={'positive':lambda a:[v for v in a if v>0],'even':lambda a:[v for v in a if v%2==0],
     'unique':lambda a:list(dict.fromkeys(a)),'square':lambda a:[v*v for v in a],
     'absolute':lambda a:list(map(abs,a)),'negate':lambda a:[-v for v in a]}
 else:
  need(all(type(v)==str and len(v)<=128 and all(32<=ord(ch)<127 for ch in v) for v in x))
  end={'first':lambda a:a[0] if a else None,'last':lambda a:a[-1] if a else None,'size':len}
  f={'lower':lambda a:list(map(str.lower,a)),'upper':lambda a:list(map(str.upper,a)),
     'trim':lambda a:[v.strip(' ') for v in a],'nonempty':lambda a:list(filter(bool,a)),
     'distinct':lambda a:list(dict.fromkeys(a)),'sort':sorted,'reverse':lambda a:a[::-1]}
 need(ops[-1] in end and all(a in f for a in ops[:-1]))
 for a in ops[:-1]:
  x=f[a](x)
  if name=='numbers':need(all(abs(v)<=1000000000000 for v in x))
 return end[ops[-1]](x)
class Session:
 def __init__(self,name,book=None):
  self.name=name;self.book=list(profiles[name] if book is None else book)
  self.offer=hello(name,self.book);self.ready=False;self.last=-1
 def receive(self,msg):
  if not self.ready:
   if msg!=self.offer:return ['error','profile']
   self.ready=True;return list(self.offer)
  try:
   need(type(msg)==list and len(msg)==3)
   if msg[0]=='b':
    _,start,rows=msg
    need(type(start)==int and start>self.last and type(rows)==list and 1<=len(rows)<=32 and start+len(rows)-1<=2147483647)
    need(all(type(row)==list and len(row)==2 for row in rows))
    results=[execute(self.name,self.book,code,x) for code,x in rows]
    self.last=start+len(rows)-1
    return [start,results]
   i,code,x=msg
   need(type(i)==int and self.last<i<=2147483647)
   y=execute(self.name,self.book,code,x)
   self.last=i
   return [i,y]
  except ValueError:return ['error','invalid']
if __name__=='__main__':
 session=Session(sys.argv[1])
 for line in sys.stdin:
  try:print(pack(session.receive(json.loads(line))),flush=True)
  except (ValueError,RecursionError):print('["error","invalid"]',flush=True)
