"""Run two deterministic POOL handoffs without network access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from pool import encode, run
from .adapters import chat_context, event_counts, match_papers, wallet_snapshot, work_brief


def handoff(db, task, source, worker, instruction, solve):
    def send(actor, command):
        reply = run(str(db), actor, command)
        if not reply["ok"]:
            raise RuntimeError(reply["error"])
        return reply["data"]

    send("planner", f"PUT input/{task} {encode(source)}")
    send("planner", f"POST {task} USING input/{task} {encode(instruction)}")
    claim = send(worker, f"TAKE {task}")
    context = send(worker, "GET " + claim["source"])["value"]
    result = solve(context)
    send(worker, f"DONE {task} {claim['ticket']} AS output/{task} {encode(result)}")
    key = send("planner", f"CHECK {task}")["result"]
    return send("planner", "GET " + key)["value"]


def research_job(db, export, conversation_id, board, listing_id, feed):
    source = dict(context=chat_context(export, conversation_id),
                  work=work_brief(board, listing_id))

    def solve(data):
        brief = data["work"]
        query = " ".join((brief["title"], brief["brief"], data["context"]))
        return dict(deliverables=brief["deliverables"], papers=match_papers(feed, query)[:3])

    return handoff(db, "research", source, "reader", "Rank papers for the selected brief", solve)


def audit_job(db, events, bot_id, snapshot):
    source = dict(events=event_counts(events, bot_id), reported=wallet_snapshot(snapshot))

    def solve(data):
        delta = {k: n - data["reported"][k] for k, n in data["events"].items()}
        return dict(event_minus_reported=delta, counts_match=not any(delta.values()),
                    reported_ratio=data["reported"]["finalCreditRatio"])

    return handoff(db, "audit", source, "reviewer", "Compare the two activity counts", solve)


def demo():
    sample = json.loads(Path(__file__).with_name("sample.json").read_text(encoding="utf-8"))
    with TemporaryDirectory() as folder:
        db = Path(folder) / "pool.db"
        return {"research": research_job(db, **sample["research"]),
                "audit": audit_job(db, **sample["audit"])}


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
