"""English intent to semantic operations to deterministic A0 execution."""
import argparse
import csv
import json
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

from a0 import Session, compile_ops, hello, pack, profiles
from live_compare import PROTOCOL
from provider import generate
from suite import FAMILIES, build

def plan_prompt(kind, instruction):
    return (
        'Translate the English instruction into an ordered list of operation names. '
        'Return only a JSON object with one key "ops" whose value is the list. '
        'Use exactly one reduction at the end. Each earlier operation transforms the list. '
        'Choose only from the operations in this profile. '
        f'Names in order: {pack(profiles[kind])}. {PROTOCOL[kind]} '
        f'English instruction: {pack(instruction)}'
    )

def compile_plan(kind, raw):
    plan=json.loads(raw)
    if type(plan) is not dict or set(plan)!={"ops"}:
        raise ValueError("plan object")
    ops=plan["ops"]
    if type(ops) is not list or not 1<=len(ops)<=16 or not all(type(op) is str for op in ops):
        raise ValueError("operation sequence")
    terminal={"sum","min","max","count"} if kind=="numbers" else {"first","last","size"}
    if ops[-1] not in terminal or any(op in terminal for op in ops[:-1]):
        raise ValueError("terminal operation")
    return ops,compile_ops(kind,ops)

def run(output, mode="fixture"):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    by_family=defaultdict(list)
    for row in build():
        by_family[row[1]].append(row)
    results=[];plans=[]
    sessions={kind:Session(kind) for kind in ("numbers","words")}
    for kind, session in sessions.items():
        assert session.receive(hello(kind))==hello(kind)
    for domain,kind,instruction,gold_ops,_ in FAMILIES:
        rows=by_family[domain]
        groups=[[row] for row in rows] if mode=="per-input" else [rows]
        for group in groups:
            raw=None;usage=None;ops=None;code=None;error=None
            prompt=plan_prompt(kind,instruction)
            if mode=="per-input":
                prompt+=" Example input for this task: "+pack(json.loads(group[0][3])[2])
            t=time.monotonic()
            try:
                raw,usage=(pack({"ops":gold_ops}),None) if mode=="fixture" else generate("Gemini",prompt)
                ops,code=compile_plan(kind,raw)
            except Exception as exc:
                error=type(exc).__name__
            plans.append(dict(domain=domain,kind=kind,ids=[r[0] for r in group],expected_ops=gold_ops,
                              actual_ops=ops,code=code,usage=usage,error=error,seconds=round(time.monotonic()-t,3),raw=raw,prompt=prompt))
            for key,_,_,english,_,expected in group:
                data=json.loads(english)[2]
                reply=sessions[kind].receive([key,code,data]) if code is not None else None
                correct=reply is not None and pack(reply)==pack([key,expected])
                results.append(dict(id=key,domain=domain,reply=reply,expected=expected,correct=correct))
    with (output/"answers.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    (output/"plans.jsonl").write_text("".join(pack(row)+"\n" for row in plans))
    usage=[r["usage"] for r in plans if r["usage"]]
    summary=dict(mode=mode,plans=len(plans),valid_plans=sum(r["code"] is not None for r in plans),
                 exact_plans=sum(r["expected_ops"]==r["actual_ops"] for r in plans),answers=len(results),
                 correct=sum(r["correct"] for r in results),input_tokens=sum(u.get("promptTokenCount",0) for u in usage),
                 total_tokens=sum(u.get("totalTokenCount",0) for u in usage),usage_records=len(usage),
                 median_planning_seconds=round(statistics.median(r["seconds"] for r in plans),3),
                 failures=[(r["domain"],r["actual_ops"],r["error"]) for r in plans if r["expected_ops"]!=r["actual_ops"]],
                 incorrect_ids=[r["id"] for r in results if not r["correct"]])
    (output/"summary.json").write_text(pack(summary))
    print(pack(summary))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["fixture","family","per-input"],default="fixture")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    run(a.output,a.mode)
