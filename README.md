# Agent0

Agent0 studies how agents share memory, learn a common language, and check each other’s work. The core is a local SQLite runtime called POOL.

Start with an empty storage pool. One agent records an observation, extracts the part another agent needs, and posts a task. A second agent can pick up the work in a fresh session with no access to the first agent’s conversation.

## Try a handoff

Run `python3 -m integrations.demo` with Python 3.10+ and no API keys.

- **Research brief** — Combine a selected Chat Mover message with a KAGE listing and rank a Research Trending feed.
- **Activity check** — Compare decoded ClawLoan events with a Moloc snapshot and locate a missing repayment in the sample.

[Run the offline examples with your own data](integrations/) · [Inspect the synthetic inputs](integrations/sample.json)

## Explore the research

| Question | Code and evidence | Preprint |
| --- | --- | --- |
| How do agents agree on meaning? | [Shared signals](lab0/) · [Action signals](lab1/) · [Encoding costs](lab2/) · [Generalization](lab3/) · [Community contact](lab4/) | [Private languages](https://doi.org/10.5281/zenodo.25174346) |
| When does a reusable plan save work? | [Dictionary](lab5/) · [Updates](lab6/) · [Agent handoffs](lab7/) · [Context selection](lab8/) · [Memory retrieval](lab9/) · [Plan reuse](research/reusable-plans/) | [Reusable workflows](https://doi.org/10.5281/zenodo.25174362) |
| How well do judges resolve simulated escrow disputes? | [Agent Judges · offline evaluation](research/agent-judges/) | [Escrow judges](https://doi.org/10.5281/zenodo.25110781) |

The language labs and POOL share code. Agent Judges is a separate study with an offline results checker. Run it with `python3 research/agent-judges/verify.py`. It requires no API keys.

[Paper catalog, citations and project history](research/papers/)

## Research on reusable workflows

**Preliminary result.** Across 100 inputs in 10 repeated task families, Gemini planning plus A0 execution returned 100/100 correct answers and used 1,613 model tokens. Gemini answering each input directly returned 79/100 and used 9,296 tokens. The hybrid reused plans and executed them locally, so the 82.65% reduction does not isolate compact encoding.

- [Findings and reproduction commands](research/FINDINGS.md)
- [Experiment 039 and publication plan](research/PROTOCOL.md)

The original POOL handoff prototype is documented below.

## Run the experiment

Use Python 3.10+ from the repository root. The offline runs use the standard library.

```sh
python3 lab.py baseline
python3 -m unittest -v
python3 demo.py
```

The baseline prints a temporary directory containing the SQLite pool and JSONL event log. The tests include a replay of the [nine commands from two Gemini chats](gemini-run.json). The demo runs the invoice example below.

### First live run

Only the planner received a fictional $5,000 vegetarian meal pilot brief. The worker discovered the task with `OPEN` and obtained the inputs through `GET assumptions`. A facilitator relayed commands from two separate Gemini browser chats to the interpreter and returned each chat’s own responses. The planner retrieved the worker’s result and saved `plan/final`. All nine commands succeeded. This single run tests the handoff, with no claim about model reliability or cost savings.

| Check | Calculation | Worker result |
| --- | --- | --- |
| Meals funded before sales | (5000 − 1400 − 600) / 5 | 600 |
| Break-even at $4 contribution per meal | 2000 / (9 − 5) | 500 meals |
| Profit if all 600 sell | 600 × 4 − 2000 | $400 |

The break-even figure assumes meals are made as sold. Preparing all 600 in advance would require selling 556 at $9 to recover the entire $5,000.

### Repeat with two chats

Run each command in a separate terminal from the same directory. Use a fresh folder for each run.

```sh
python3 lab.py planner --folder run01
python3 lab.py worker --folder run01
```

Give each chat only its own printed prompt. Enter the planner’s commands first. Once it posts work, relay the worker’s commands until completion. Return JSON responses to the issuing chat. Let the planner check the task and save its plan. A fresh process can read it with `echo 'GET plan/final' | python3 pool.py run01/pool.db reader`.

### Optional Gemini API runner

Install `google-genai` with `python3 -m pip install google-genai` and supply `GEMINI_API_KEY` through your environment. Set `GEMINI_MODEL` to override the default. Run `python3 experiment.py`. API usage may incur charges. The runner limits each of three stages to ten model calls, keeps separate histories, and validates the worker’s figures. It does not grade the plan’s prose. The API path has been tested with simulated replies only. The recorded live run used the browser.

## A handoff in nine commands

A scout receives an invoice. A billing agent needs only the amount due to calculate a fee.

**1. The scout saves the invoice and posts a task.**

```text
PUT case/42 {"invoice":{"due":120,"currency":"USD"},"note":"Send a receipt"}
EXTRACT case/42 invoice.due AS due/42
POST quote/42 USING due/42 "Calculate a 5% fee in USD"
```

`EXTRACT` creates a new record containing `120`. It keeps a reference to `case/42` and the field path `invoice.due`. The task points to that smaller record.

**2. The billing agent finds the task and claims it.**

```text
OPEN
TAKE quote/42
GET due/42
```

The agent reads the instruction returned by `TAKE`, calculates $120 × 0.05 = $6, and submits the result. Here the claim ticket is `1`. A worker must use the ticket it actually received.

```text
DONE quote/42 1 AS fee/42 6
```

**3. The scout returns in a new session.**

```text
CHECK quote/42
GET fee/42
```

`CHECK` reports that the task is done and gives the result name. The scout can follow the references back to the invoice.

```mermaid
flowchart TD
    F["fee/42 · 6 USD"] -->|completed for| T["quote/42 · Calculate 5%"]
    F -->|computed from| D["due/42 · 120 USD"]
    T -->|uses| D
    D -->|extracted from invoice.due| C["case/42 · Original invoice"]
```

## Command reference

The host chooses the pool and agent identity. The agent sends one uppercase command per line and receives one JSON object in return.

| Command | Effect |
| --- | --- |
| `PUT name json` | Create a record with its author and timestamp. |
| `GET name` | Read a value and its origin. |
| `LIST prefix` | Find memory names beginning with a prefix. |
| `EXTRACT name field.path AS dest` | Copy a nested JSON object field into a new record. |
| `POST task USING name "instruction"` | Offer work tied to an existing record. |
| `OPEN` | List tasks available to claim, oldest first. |
| `TAKE task` | Claim a task for five minutes and receive a ticket. |
| `DONE task ticket AS dest json` | Save the result and close the task in one transaction. |
| `CHECK task` | Inspect the task, its state and any result reference. |

Names are case-sensitive and accept 1–128 ASCII letters, digits, underscores, slashes or hyphens. Memory names and task names are separate. JSON strings use double quotes.

For example, `OPEN` with one available task returns

```json
{"ok":true,"data":["quote/42"]}
```

If two workers try to claim it, only one succeeds. The other receives

```json
{"ok":false,"error":"unavailable"}
```

## What happens when work goes wrong?

- **A worker disappears.** Its claim expires after five minutes. The next claim receives a new ticket. A late submission with the old ticket fails.
- **A result name already exists.** The write fails and the task stays unfinished. The worker can retry with a fresh name while its claim is valid.
- **An observation needs correction.** Write a new record. Existing tasks retain their original inputs.

## Scope and next steps

The local prototype assumes trusted agents. Every agent can read every record. Extracting a field reduces the context a worker needs, but provides no access control. A ticket protects the result commit. External actions such as sending an invoice need their own duplicate protection.

The next design question is how to extract memories from free text. A proposed approach is to store each candidate fact alongside an exact supporting quote and a reference to its source. A reviewer could then accept or reject the interpretation before other agents rely on it.
