"""Compare 100 everyday instructions in plain English and A0."""
import csv
import json
import random
import statistics
from collections import Counter
from pathlib import Path

from a0 import Session, compile_ops, hello, pack, profiles

# Each description is paired with its own reference implementation.
FAMILIES = [
    ("Sales", "numbers", "Ignore refunds and zero entries, then add the remaining sales amounts.", ["positive","sum"], lambda x: sum(v for v in x if v>0)),
    ("Inventory", "numbers", "Find the smallest positive stock count. Return zero if none is positive.", ["positive","min"], lambda x:min((v for v in x if v>0),default=0)),
    ("Ticketing", "numbers", "Count distinct ticket IDs, including zero if it appears.", ["unique","count"], lambda x:len(set(x))),
    ("Forecasting", "numbers", "Find the largest absolute forecast error. Return zero for an empty list.", ["absolute","max"], lambda x:max(map(abs,x),default=0)),
    ("Event check-in", "numbers", "Count positive even badge IDs, counting repeats.", ["positive","even","count"], lambda x:sum(v>0 and v%2==0 for v in x)),
    ("Mailing list", "words", "Trim spaces, lowercase the labels, drop blanks, and count distinct labels.", ["trim","lower","nonempty","distinct","size"], lambda x:len({v.strip(" ").lower() for v in x if v.strip(" ")})),
    ("Customer support", "words", "Trim spaces and return the first nonblank subject. Return null if none remain.", ["trim","nonempty","first"], lambda x:next((v.strip(" ") for v in x if v.strip(" ")),None)),
    ("Vendor directory", "words", "Trim spaces, uppercase the names, drop blanks, sort alphabetically, and return the first name. Return null if empty.", ["trim","upper","nonempty","sort","first"], lambda x:min((v.strip(" ").upper() for v in x if v.strip(" ")),default=None)),
    ("Meeting log", "words", "Trim spaces and return the last nonblank agenda entry. Return null if none remain.", ["trim","nonempty","last"], lambda x:next((v.strip(" ") for v in x[::-1] if v.strip(" ")),None)),
    ("Product catalog", "words", "Trim spaces, drop blanks, remove exact duplicate names, and count the remaining names. Keep case distinctions.", ["trim","nonempty","distinct","size"], lambda x:len({v.strip(" ") for v in x if v.strip(" ")})),
]
WORDS = [" Invoice ","Can we reschedule?","", "APPLE", "apple", " Pear", "Shipping status", "apple ", " ", "Supplier 4", "supplier 4","Budget review"]

def build():
    rows=[]
    for idx,(domain,kind,instruction,ops,expected) in enumerate(FAMILIES):
        rng = random.Random(36000+idx)
        for j in range(10):
            if j==0:
                data=[]
            elif kind=="words":
                data=rng.choices(WORDS,k=5+j)
            elif domain=="Ticketing":
                data=rng.choices(range(7),k=5+j)
            else:
                data=[rng.randint(-25,40) for _ in range(5+j)]
            key=idx*10+j+1
            # Match the request ID, data and response shape in both arms.
            english=pack([key,instruction,data])
            code=compile_ops(kind,ops)
            compact=pack([key,code,data])
            rows.append((key,domain,kind,english,compact,expected(data)))
    return rows

def main():
    try:
        import tiktoken
        measures={name:(lambda s,enc=tiktoken.get_encoding(name):len(enc.encode_ordinary(s)))
                  for name in ("o200k_base","cl100k_base")}
    except (ImportError,OSError,ValueError):
        measures={}
    measures={"utf8_bytes":lambda s:len(s.encode()),**measures}
    rows=build()
    totals={name:Counter() for name in measures}
    sessions={kind:Session(kind) for kind in ("numbers","words")}
    setups=[]
    for kind,session in sessions.items():
        offer=hello(kind)
        reply=session.receive(offer)
        assert reply==offer
        setups.extend(map(pack,[offer,reply]))
    detail=[]
    for key,domain,kind,english,compact,expected in rows:
        answer=pack([key,expected])
        got=sessions[kind].receive(json.loads(compact))
        assert pack(got)==answer,(key,got,expected)
        detail.append(dict(id=key,domain=domain,profile=kind,plain_request=json.loads(english),
                           compact_request=json.loads(compact),expected=expected))
        for name,measure in measures.items():
            totals[name].update({"english":measure(english)+measure(answer),"a0":measure(compact)+measure(answer)})
    Path("tasks.jsonl").write_text("".join(pack(r)+"\n" for r in detail),encoding="utf-8")
    stats=[]
    for name,m in measures.items():
        t=totals[name];setup=sum(map(m,setups))
        stats.append([name,t["english"],t["a0"],setup,t["a0"]+setup,round(100*(1-(t["a0"]+setup)/t["english"]),2)])
    with open("summary.csv","w",newline="") as f:
        w=csv.writer(f);w.writerow(["measure","plain","a0_warm","a0_setup","a0_total","savings_pct"]);w.writerows(stats)
    print(stats)

if __name__=="__main__":
    main()
