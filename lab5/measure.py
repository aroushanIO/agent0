from tempfile import TemporaryDirectory
from random import Random
import tiktoken
from a0 import Host,SOURCE
from demo import exchange

enc=tiktoken.get_encoding('o200k_base')
def counts(lines):
    return sum(len(l.encode()) for l in lines),sum(len(enc.encode(l)) for l in lines)

rng=Random(42)
lines=[]
with TemporaryDirectory() as folder:
    host=Host(folder)
    for i in range(100):
        values=[rng.randrange(-100,101) for _ in range(5)]
        op='snlh'[i%4]
        result,commands=exchange(host,i,op,values)
        reference={'s':sum(values),'n':5,'l':sorted(values)[0],'h':sorted(values)[-1]}
        if reference[op]!=result: raise RuntimeError(i)
        lines.extend(commands)
    long=[host.codec.expand(l) for l in lines]
    print('Completed 100 scripted handoffs, 25 per operation')
    print('Request totals (UTF-8 bytes, o200k_base tokens)')
    print('POOL',counts(long))
    print('A0/1',counts(lines))
    print('One dictionary copy',counts([SOURCE.read_text()]))
