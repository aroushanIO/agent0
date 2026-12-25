import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pool import run
from .adapters import chat_context, event_counts, match_papers, wallet_snapshot, work_brief
from . import audit_job, research_job
from .demo import demo


class AdapterTests(unittest.TestCase):
    def setUp(self):
        data = json.loads(Path(__file__).with_name("sample.json").read_text())
        self.job = data["research"]
        self.audit = data["audit"]
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = str(Path(directory.name) / "example.db")

    def test_replay(self):
        result = demo()
        self.assertEqual([p["id"] for p in result["research"]["papers"]], ["demo-1", "demo-2"])
        self.assertEqual(result["audit"]["event_minus_reported"], {"borrowCount": 0, "repayCount": 1})
        self.assertFalse(result["audit"]["counts_match"])

    def test_selected_context_only(self):
        chats = self.job["export"]["conversations"]
        chats.append({"uuid": "other", "messages": [{"sender": "human", "text": "private"}]})
        chats[0]["messages"].insert(0, {"sender": "human", "text": "old"})
        chats[0]["messages"][1]["attachments"] = ["notes"]
        research_job(self.db, **self.job)
        saved = run(self.db, "reader", "GET input/research")["data"]["value"]
        self.assertEqual(saved, {"context": "Focus on retrieval cost.",
                                 "work": work_brief(self.job["board"], "job-a")})
        self.assertEqual(run(self.db, "reader", "CHECK research")["data"]["state"], "done")

    def test_unavailable_conversation(self):
        export = self.job["export"]
        with self.assertRaises(ValueError):
            chat_context(export, "missing")
        export["conversations"] *= 2
        with self.assertRaises(ValueError):
            chat_context(export, "chat-a")

    def test_closed_work(self):
        self.job["board"]["listings"][0]["status"] = "completed"
        with self.assertRaises(ValueError):
            research_job(self.db, **self.job)

    def test_ranking(self):
        feed = self.job["feed"]
        feed["papers"].reverse()
        self.assertEqual(match_papers(feed, "unrelated"), [])
        self.assertEqual([h["id"] for h in match_papers(feed, "memory")], ["demo-1", "demo-2"])

    def test_both_repayment_events(self):
        rows = self.audit["events"]
        rows.append({"event": "Repaid", "args": {"botId": 42}})
        self.assertEqual(event_counts(rows, "42"), {"borrowCount": 2, "repayCount": 2})

    def test_matching_snapshot(self):
        self.audit["snapshot"]["stats"]["repayCount"] = 1
        self.assertTrue(audit_job(self.db, **self.audit)["counts_match"])

    def test_invalid_stats(self):
        for bad in [True, -1, "2", None]:
            self.audit["snapshot"]["stats"]["repayCount"] = bad
            with self.assertRaises(ValueError):
                wallet_snapshot(self.audit["snapshot"])

    def test_failed_lookup(self):
        with self.assertRaises(ValueError):
            wallet_snapshot({"success": False})

    def test_legacy_imports(self):
        from . import demo as legacy
        self.assertIs(legacy.research_job, research_job)
        self.assertIs(legacy.audit_job, audit_job)

    def test_jobs_share_one_pool(self):
        research_job(self.db, **self.job)
        audit_job(self.db, **self.audit)
        for task in ("research", "audit"):
            state = run(self.db, "planner", "CHECK " + task)["data"]
            self.assertEqual(state["state"], "done")
            self.assertEqual(state["result"], "output/" + task)
