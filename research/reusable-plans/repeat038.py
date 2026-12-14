"""Second 100-input benchmark, with new task families and explicit outputs."""
import csv
import json
import random
import statistics
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError

import hybrid
from a0 import Session, compile_ops, hello, pack
from provider import generate

FAMILIES = [
 ("Ledger reversals","numbers","Negate each adjustment and add up the results.",["negate","sum"],lambda x:-sum(x)),
 ("Quality readings","numbers","Square every reading and find the smallest square. Use zero for an empty list.",["square","min"],lambda x:min((v*v for v in x),default=0)),
 ("Travel deviations","numbers","Take absolute values, deduplicate those values, and count them.",["absolute","unique","count"],lambda x:len({abs(v) for v in x})),
 ("Warehouse batches","numbers","Keep the even batch counts, including negative even counts and zero, then sum them.",["even","sum"],lambda x:sum(v for v in x if v%2==0)),
 ("Usage adjustments","numbers","Keep distinct positive adjustments and sum them.",["positive","unique","sum"],lambda x:sum({v for v in x if v>0})),
 ("Queue playback","words","Take the first entry from the original list, including a blank entry if first. Return null for an empty list.",["first"],lambda x:x[0] if x else None),
 ("Inbox labels","words","Lowercase every label without trimming spaces, sort in ascending ASCII order, and return the last item. Return null for an empty list.",["lower","sort","last"],lambda x:max(map(str.lower,x),default=None)),
 ("Roster cleanup","words","Trim spaces, drop empty strings, and count remaining entries including repeats.",["trim","nonempty","size"],lambda x:sum(bool(v.strip(" ")) for v in x)),
 ("Asset naming","words","Uppercase all entries without trimming spaces, remove duplicates, and count distinct values. Count empty strings if present.",["upper","distinct","size"],lambda x:len(set(map(str.upper,x)))),
 ("Manual index","words","Trim spaces, drop blanks, sort in ascending ASCII order with case preserved, and return the last entry. Use null if none remain.",["trim","nonempty","sort","last"],lambda x:max((v.strip(" ") for v in x if v.strip(" ")),default=None)),
]
WORDS=[" Alpha ","delta","DELTA",""," ", "shipment","Echo","y-32"," zero","DELTA ","open"," Alpha","Zebra","!final","09"]

def build():
    data=[]
    for i,(domain,profile,instruction,ops,answer) in enumerate(FAMILIES):
        rng=random.Random(38000+i)
        for j in range(10):
            key=i*10+j+1
            x=[] if j==9 else (rng.choices(WORDS,k=j+4) if profile=="words" else [rng.randint(-29,36) for _ in range(j+4)])
            data.append((key,domain,profile,pack([key,instruction,x]),pack([key,compile_ops(profile,ops),x]),answer(x)))
    return data

def run(out,live=False):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    rows=build()
    reference={key:expected for key,_,_,_,_,expected in rows}
    sessions={kind:Session(kind) for kind in ("numbers","words")}
    for kind,session in sessions.items():
        session.receive(hello(kind))
    for key,domain,kind,_,message,expected in rows:
        assert pack(sessions[kind].receive(json.loads(message)))==pack([key,expected]),domain
    english=[]
    order=rows[:]
    random.Random(38001).shuffle(order)
    errors=Counter()
    with (out/"english.jsonl").open("w") as stream:
        for key,domain,kind,frame,_,expected in order:
            _,instruction,values=json.loads(frame)
            prompt=("Solve the task. Return a JSON object with exactly one key, result. "
                    "Its value must be the final scalar (integer, string or null), never a list or a restatement of the input. "
                    f"Task: {instruction}\nValues: {pack(values)}")
            start=time.monotonic()
            raw=None;usage=None;error=None;correct=False;valid=False
            try:
                raw,usage=generate("Gemini",prompt) if live else (pack({"result":expected}),None)
                got=json.loads(raw)
                valid=type(got) is dict and set(got)=={"result"} and type(got["result"]) in (str,int,type(None))
                correct=valid and pack(got["result"])==pack(expected)
            except Exception as exc:
                error=f"HTTP {exc.code}" if isinstance(exc,HTTPError) else type(exc).__name__
                errors[error]+=1
            row=dict(id=key,domain=domain,prompt=prompt,raw=raw,expected=expected,valid=valid,
                     correct=correct,usage=usage,error=error,seconds=round(time.monotonic()-start,3))
            english.append(row);stream.write(pack(row)+"\n");stream.flush()
            if error in ("HTTP 401","HTTP 403","HTTP 404","HTTP 429"):
                print("Stopped early:",error)
                break
            if len(english)%20==0:print("English progress:",len(english),"/100",flush=True)
    if len(english)!=len(rows):
        print("English arm incomplete. Hybrid not started.")
        return
    hybrid.FAMILIES=FAMILIES
    hybrid.build=build
    hybrid.run(out/"hybrid","family" if live else "fixture")
    plans=[json.loads(line) for line in (out/"hybrid"/"plans.jsonl").read_text().splitlines()]
    local={int(row["id"]):row["correct"]=="True" for row in csv.DictReader((out/"hybrid"/"answers.csv").open())}
    first=[r for r in english if (r["id"]-1)%10==0]
    def tokens(data):
        return sum((r["usage"] or {}).get("totalTokenCount",0) for r in data)
    def inputs(data):
        return sum((r["usage"] or {}).get("promptTokenCount",0) for r in data)
    summary={"mode":"live" if live else "fixture", "english":{"requests":len(english),"correct":sum(r["correct"] for r in english),
                          "valid_scalar_frames":sum(r["valid"] for r in english),"tokens":tokens(english),"input":inputs(english),
                          "usage_records":sum(r["usage"] is not None for r in english),
                          "median_seconds":round(statistics.median(r["seconds"] for r in english),3),"errors":dict(errors)},
             "hybrid":json.loads((out/"hybrid"/"summary.json").read_text()),
             "first_input_only":{"english_tokens":tokens(first),"english_correct":sum(r["correct"] for r in first),
                                 "hybrid_tokens":tokens(plans),"hybrid_correct":sum(local[r["id"]] for r in first)},
             "paired":{"both":sum(r["correct"] and local[r["id"]] for r in english),
                       "english_only":sum(r["correct"] and not local[r["id"]] for r in english),
                       "hybrid_only":sum(not r["correct"] and local[r["id"]] for r in english)}}
    (out/"comparison.json").write_text(pack(summary))
    print("Experiment 038 final:",pack(summary),flush=True)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    run(a.output,a.live)
