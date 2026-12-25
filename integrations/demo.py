"""Run two deterministic POOL handoffs without network access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .workflows import audit_job, handoff, research_job


def demo():
    sample = json.loads(Path(__file__).with_name("sample.json").read_text(encoding="utf-8"))
    with TemporaryDirectory() as folder:
        db = Path(folder) / "pool.db"
        return {"research": research_job(db, **sample["research"]),
                "audit": audit_job(db, **sample["audit"])}


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
