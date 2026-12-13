# Experiment 009 · What belongs in the worker's context?

[Results](RESULTS.md) · [Synthetic workload](workload.py) · [Worker replies and timings](traces.json) · [SQLite replay](replay.py)

**Keep the dictionary at the adapter and select the field before dispatch.** In this pilot, retaining the dictionary in chat saved 5.30% of visible text versus compact JSON with full records. Giving workers just the requested array and operation saved 54.25% versus the same baseline. The latter also changes the layout and instructions, so the percentage measures that entire design.

## Design

Gemini and Claude each used four persistent threads and one fresh onboarding thread. The observed interface labels were Hydrogen and Opus 5.5 High. No provider version was pinned. A deterministic dispatcher generated 100 distinct jobs in four batches of 25. Each job selects one of three integer arrays. Both workers solved the same jobs in the same order. There were 34 responses, 850 integer answers, and no submitted retries. Repetitions are paired observations, not 850 independent jobs.

| Thread | What each worker received |
|---|---|
| JSON tuples | Full records and a compact list of ID, field and operation triples |
| M1 repeated | Full records, compact jobs and all current definitions each turn |
| M1 persistent | Same records and jobs, first three definitions once, two more at job 51, no reminders on turns 2 and 4 |
| M1 newcomer | Fresh thread repeating the last 25 jobs with all five definitions |
| Selected field | One list of ID, operation and selected array tuples. No dictionary in chat |

The initial codes mean sum net, minimum stock and count active. The update adds maximum net and sum stock. These are fixed, experiment-local extensions of the first snapshot from Experiment 007. No online rule discovery occurred. The same conversation represents a persistent worker for four turns. This does not test long-term retention after closing a chat.

The selected-field trial was added after seeing the other results. It ran last and used JSON tuples. This is an exploratory comparison of how much information to send. Short symbols alone did not deliver the large saving. In the live run, Python selected the required field. An independent replay then loaded each full record into SQLite, expanded the versioned macros, checked that the claim selected precisely the same data and operation, submitted each recorded worker answer, and checked readback. Both replays passed 100/100. The live models did not access the database directly.

## Measurement boundaries

- Keys g and c are Gemini and Claude. The final digit of a trial name is the zero-based batch. Each visible answer array is checked against an independent Python calculation using the original arrays. The n field records rendered code blocks including collapsed blocks. The final visible array is scored.
- Counts use o200k_base for the exact synthetic user text and returned JSON arrays, excluding Markdown fences. Provider usage, internal reasoning, tool calls, system messages, billing and cache behavior were unavailable. Two Gemini selected-field replies showed collapsed code controls despite the no-tools request. No internal code is recorded or priced.
- The full replay column models prior text being sent again each turn without discounts. It is a sensitivity check. For example, replaying all prior text for persistent M1 costs more modeled tokens than sending fresh repeated instructions without history. Whether that happens depends on backend behavior.
- Times cover browser submission to observation of the completion control, including network, rendering and polling overhead. The first persistent batch was checked separately. Each provider pair ran concurrently. Eight observations per main condition, non-randomized order and possible tool use make the speed comparison exploratory. These times exclude prompt construction and database replay.
- No API keys were configured. No provider-reported costs or inference-speed claims can be made from these chats. This simple arithmetic workload can also be computed deterministically without an LLM.

## Reproduce offline

From the repository root with Python 3.12 and access to tokenizer data on first use, run

```sh
cd lab8
python3 -m pip install tiktoken==0.14.0
python3 -m unittest -v
python3 score.py
python3 replay.py
```

These commands rescore the recorded responses without contacting the providers. The next useful test is a randomized comparison of full and selected records on tasks that need judgment, with identical formatting and provider usage receipts.
