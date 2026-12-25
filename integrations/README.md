# Five project formats, two Agent0 handoffs

Run from the repository root with Python 3.10 or newer.

```sh
python3 -m integrations.demo
python3 -m unittest integrations.test_adapters
```

The demo uses the standard library and a temporary SQLite pool. All [inputs](sample.json) are fictional. No credentials, web requests or wallet are required. The adapters accept parsed Python dictionaries and lists. They read selected fields from saved records without modifying the source applications.

## Reuse the workflows

Both examples use the same [POOL task runner](workflows.py). Import the jobs directly from the repository root. The following example uses the bundled fixtures and one temporary pool for both tasks.

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from integrations import research_job, audit_job

sample = json.loads(Path("integrations/sample.json").read_text(encoding="utf-8"))
with TemporaryDirectory() as folder:
    db = Path(folder) / "pool.db"
    print(research_job(db, **sample["research"])["papers"])
    print(audit_job(db, **sample["audit"])["event_minus_reported"])
```

Use [adapters.py](adapters.py) to inspect the field selection and scoring logic independently. The [demo module](demo.py) remains available for existing imports.

## Find papers for a brief

A planner selects one conversation and one open listing by ID. It writes the last human message, title, brief and deliverables to POOL. A reader claims the task, ranks a local paper feed by distinct matching terms and returns up to three matches. Ties use the paper ID. The sample should return demo-1 and demo-2 in that order.

| Input | Source format | Fields used |
| --- | --- | --- |
| Chat Mover | [JSON export](https://github.com/aroushanIO/chat-moverIO/blob/7da5a28c636a91bef459a65a7186786934c78889/extension/app.js) and [normalized messages](https://github.com/aroushanIO/chat-moverIO/blob/7da5a28c636a91bef459a65a7186786934c78889/extension/core.js) | conversations, uuid, messages, sender, text |
| KAGE | [Work board response](https://github.com/aroushanIO/earnitnow/blob/fe6450a7368ba685dcc4b6dcfcedd203dfa3a4fe/worker/work-board.js) | listings, id, status, title, brief, deliverables |
| Research Trending | [Saved feed](https://github.com/aroushanIO/research-trending/blob/355f83d2898e0f1ed5d26d10c21577ffc67b9e30/build_pages.py) and [paper metadata](https://github.com/aroushanIO/research-trending/blob/355f83d2898e0f1ed5d26d10c21577ffc67b9e30/app.py) | papers, id, title, abstract |

Use `research_job(db, export, conversation_id, board, listing_id, feed)` from [workflows.py](workflows.py) with a fresh database path. Supply the list response from KAGE and the full feed object from Research Trending. Refresh the source data before use. Status is read from the snapshot. The last human message is copied verbatim and may contain sensitive information. Review it first. All actors in a POOL database can read its records.

## Compare activity counts

The reviewer compares a selected bot’s event totals with a wallet snapshot. The fixture deliberately reports one fewer repayment than the event log. Positive differences mean more events were observed than reported.

| Input | Source format | Fields used |
| --- | --- | --- |
| ClawLoan | [LendingPoolV2 events](https://github.com/aroushanIO/clawloan/blob/beb8ee2cca893b4b0429ac3cb563f044f5bdb338/contracts/src/LendingPoolV2.sol) | Decoded Borrowed, Repaid and RepaidWithProfit events with args.botId |
| Moloc | [Wallet stats example](https://github.com/aroushanIO/moloc_agent_maker/blob/b4142bca6fe3d06bec1d99d18682c4c6bdbe02a1/README.md) | success, stats.borrowCount, stats.repayCount, stats.finalCreditRatio |

Use `audit_job(db, events, bot_id, snapshot)` with decoded, deduplicated logs in the sample envelope. Use decimal IDs. The caller must verify that the wallet covers just this bot and that both sources represent the same deployment, time window and event definitions. The demo assumes those conditions for its fictional data. A mismatch alone cannot establish wrongdoing. The ratio is shown as supplied. The demo never calculates creditworthiness or submits transactions.

## Boundaries

The examples use fixed task names and a fresh pool per run. They exercise PUT, POST, TAKE, GET, DONE and CHECK. They do not connect to live services. Links above pin the source formats used when writing the adapters. The five upstream projects retain their own release and commit histories.
