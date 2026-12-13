"""Pool 0.1 | One line in, one JSON object out."""
import json
import re
import sqlite3
import sys
import time
from contextlib import closing

NAME = r"[A-Za-z0-9_/-]{1,128}"
RULES = {
    "PUT": rf"({NAME}) (.+)",
    "GET": rf"({NAME})",
    "LIST": rf"({NAME})",
    "EXTRACT": rf"({NAME}) ([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*) AS ({NAME})",
    "POST": rf"({NAME}) USING ({NAME}) (.+)",
    "OPEN": "",
    "TAKE": rf"({NAME})",
    "DONE": rf"({NAME}) ([0-9]{{1,18}}) AS ({NAME}) (.+)",
    "CHECK": rf"({NAME})",
}

def invalid_number(value):
    raise ValueError("invalid_json")

def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate_field")
    return dict(pairs)

def encode(value):
    return json.dumps(value, allow_nan=False, separators=(",", ":"))

def payload(raw):
    try:
        value = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)
        encode(value)
        return value
    except (ValueError, RecursionError):
        raise ValueError("invalid_json") from None

def run(path, agent, line):
    """Bind path and agent in the host. Only line comes from the model."""
    if not re.fullmatch(NAME, agent):
        return dict(ok=False, error="invalid_actor")
    op, _, args = line.strip().partition(" ")
    match = re.fullmatch(RULES[op], args) if op in RULES else None
    if not match:
        return dict(ok=False, error="syntax")
    try:
        with closing(sqlite3.connect(path, timeout=10)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS pool(kind TEXT, name TEXT, body TEXT, PRIMARY KEY(kind,name))")
            data = execute(db, agent, op, match.groups(), int(time.time()))
            return dict(ok=True, data=data)
    except sqlite3.IntegrityError:
        return dict(ok=False, error="already_exists")
    except sqlite3.Error:
        return dict(ok=False, error="storage_error")
    except ValueError as err:
        return dict(ok=False, error=str(err))

def execute(db, actor, op, args, now):
    def read(kind, key):
        row = db.execute("SELECT body FROM pool WHERE kind=? AND name=?", (kind,key)).fetchone()
        if row is None:
            raise ValueError("missing_" + kind)
        return json.loads(row[0])

    def save(kind, item):
        db.execute("INSERT INTO pool VALUES(?,?,?)", (kind,item["name"],encode(item)))
        return item

    def remember(key, value, **origin):
        return save("memory",dict(name=key, value=value, by=actor, at=now, **origin))

    def available(job):
        return "result" not in job and job.get("until",0) <= now

    if op == "OPEN":
        return [j["name"] for (raw,) in db.execute("SELECT body FROM pool WHERE kind='task' ORDER BY rowid")
                if available(j := json.loads(raw))]
    key, *rest = args
    if op == "LIST":
        return [n for (n,) in db.execute("SELECT name FROM pool WHERE kind='memory' ORDER BY name")
                if n.startswith(key)]
    if op == "PUT":
        return remember(key,payload(rest[0]))
    if op == "GET":
        return read("memory",key)
    if op == "EXTRACT":
        field, dest = rest
        value = read("memory",key)["value"]
        for part in field.split("."):
            if not isinstance(value,dict) or part not in value:
                raise ValueError("missing_field")
            value = value[part]
        return remember(dest,value,source=key,field=field)
    if op == "POST":
        source, raw = rest
        read("memory",source)
        instruction = payload(raw)
        if not isinstance(instruction,str) or not instruction.strip():
            raise ValueError("expected_instruction")
        return save("task",dict(name=key, by=actor, at=now, source=source,
                                instruction=instruction, ticket=0))
    job = read("task",key)
    if op == "CHECK":
        state = "done" if "result" in job else "open" if available(job) else "claimed"
        return dict(job,state=state)
    if op == "TAKE":
        if not available(job):
            raise ValueError("unavailable")
        job.update(owner=actor,until=now+300,ticket=job["ticket"]+1)
    if op == "DONE":
        ticket,dest,raw = rest
        if ("result" in job or job.get("owner") != actor or job["ticket"] != int(ticket)
                or job["until"] <= now):
            raise ValueError("invalid_claim")
        remember(dest,payload(raw),task=key,source=job["source"])
        job.update(result=dest,completed=now)
    db.execute("UPDATE pool SET body=? WHERE kind='task' AND name=?", (encode(job),key))
    return job

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 pool.py DATABASE AGENT < commands.txt")
    for command in sys.stdin:
        print(encode(run(sys.argv[1],sys.argv[2],command)),flush=True)
