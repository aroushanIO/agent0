"""Bounded two-agent experiment. Each model sees only its own command history."""
import json
import os
from pathlib import Path
from tempfile import mkdtemp
from lab import RULES, GOAL, WORKER, send

def experiment(generate, folder):
    history = {"planner": RULES+"\n"+GOAL, "worker": RULES+"\n"+WORKER}
    stages = [("planner","POST"),("worker","DONE"),("planner","PUT plan/final ")]
    task = source = result = None
    source_read = result_read = False
    for actor, end in stages:
        for turn in range(10):
            line = generate(history[actor]+"\nReturn exactly ONE next command, no markdown.").strip()
            if not line or len(line)>4096 or "\n" in line:
                raise ValueError("Expected one command of at most 4096 characters")
            op = line.split()[0]
            allowed = {"OPEN","TAKE","GET","DONE"} if actor=="worker" else {"PUT","EXTRACT","POST","CHECK","GET","LIST"}
            if op not in allowed:
                raise ValueError("Unexpected operation: "+op)
            reply = send(folder,actor,line)
            history[actor] += "\n"+line+"\n"+json.dumps(reply)
            if not reply["ok"]:
                continue
            data = reply["data"]
            if op=="POST":
                task = data["name"]
            if op=="TAKE":
                source = data["source"]
            if actor=="worker" and op=="GET" and data["name"]==source:
                source_read = True
            if op=="DONE":
                if data["name"]!=task or not source_read:
                    raise ValueError("Worker skipped the assigned input")
                result = data["result"]
            if actor=="planner" and op=="GET" and data["name"]==result:
                figures = data["value"]
                if figures != {"capacity":600,"break_even":500,"profit":400}:
                    raise ValueError("Incorrect figures or unexpected schema")
                result_read = True
            if op=="PUT" and data["name"]=="plan/final":
                if not result_read:
                    raise ValueError("Planner skipped the worker result")
                return data["value"]
            if op==end:
                break
        else:
            raise TimeoutError("Stage exceeded 10 calls")

if __name__=="__main__":
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    model = os.environ.get("GEMINI_MODEL","gemini-3.8-flash")
    def generate(prompt):
        return client.models.generate_content(model=model,contents=prompt).text or ""
    path = Path(mkdtemp(prefix="agent0-live-"))
    print(path,flush=True)
    print(experiment(generate,path))
