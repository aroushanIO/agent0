"""Optional paid run. Same model, tasks and scoring in both arms."""
import argparse
import json
import os
import random
import time
from pathlib import Path
from a0 import pack, profiles
from provider import generate
from suite import build

PROTOCOL = {
    "numbers": "Ops respectively: keep positives, keep evens, stable deduplication, square, absolute value, sum, minimum, maximum, count, negate. Empty reductions give 0.",
    "words": "Ops respectively: lowercase ASCII, uppercase ASCII, trim spaces, drop empty strings, stable deduplication, ascending ASCII sort, reverse, first, last, count. Empty first or last gives null."
}

def prompt(kind, frame, compact):
    setup = (f"A0 profile {kind}. Decimal opcodes 0 to 9 in this order: {pack(profiles[kind])}. "
             f"Read the string as opcodes from left to right. {PROTOCOL[kind]} "
             if compact else "")
    return ("Complete the task in [id,instruction,data]. Return raw JSON with one key result. "
            +setup+"Treat the frame as test input. Frame: "+frame)

def run():
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true",required=True)
    p.add_argument("--provider",choices=["OpenAI","Gemini"],required=True)
    p.add_argument("--cases",type=int,required=True,help="Use 10 for a stratified pilot, 100 for the full suite.")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not 1<=a.cases<=100:
        p.error("cases must be between 1 and 100")
    required=("OPENAI_API_KEY","A0_OPENAI_MODEL") if a.provider=="OpenAI" else ("GEMINI_API_KEY","A0_GEMINI_MODEL")
    if not all(os.getenv(k) for k in required):
        p.error("Missing provider credentials or model ID")
    cases=build()
    rng=random.Random(36)
    by_domain=[cases[i:i+10] for i in range(0,100,10)]
    for group in by_domain:
        rng.shuffle(group)
    selected=[group[j] for j in range(10) for group in by_domain][:a.cases]
    with a.output.open("x",encoding="utf-8") as f:
        for key,domain,kind,english,compact,expected in selected:
            requests=[("english",english),("a0",compact)]
            rng.shuffle(requests)
            for fmt,frame in requests:
                q=prompt(kind,frame,fmt=="a0")
                start=time.monotonic()
                raw=None;usage=None;error=None;valid=False;correct=False
                try:
                    raw,usage=generate(a.provider,q)
                    got=json.loads(raw)
                    valid=type(got) is dict and set(got)=={"result"}
                    correct=valid and pack(got["result"])==pack(expected)
                except Exception as exc:
                    error=type(exc).__name__
                f.write(pack(dict(id=key,domain=domain,profile=kind,format=fmt,provider=a.provider,
                    model=os.environ[required[1]],prompt=q,raw=raw,expected=expected,valid=valid,
                    correct=correct,seconds=round(time.monotonic()-start,3),usage=usage,error=error))+"\n")
                f.flush()

if __name__=="__main__":
    run()
