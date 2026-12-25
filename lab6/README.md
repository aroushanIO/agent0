# Experiment 007 · Can a dictionary pay for its own updates?

[Results and adoption log](RESULTS.md) · [Newcomer dictionary at task 100](language.md) · [Macro layer](evolve.py) · [Benchmark](experiment.py)

Six scripted agents use A0/1 to store a record, extract a numeric array, post a task, discover and claim it, read the input, submit a result, check completion and retrieve the result. Three agents are replaced during each run. The base language remains unchanged.

## One learned shortcut

After 100 tasks in the first shifting run, a newcomer can use `^1 42` in dictionary version 1. The host expands it to two existing requests.

```text
. a42 sales.daily.net v42
@ t42 v42 s
```

This extracts the net sales array from record a42 into v42, then posts task t42 to sum it. The two commands execute in order. An error stops the sequence. If the second command fails, the first write persists. The pair is not atomic.

## Reproduce

Run from the repository root with Python 3.12. The first tokenizer load may require access to the encoding data.

```sh
cd lab6
python3 -m pip install tiktoken==0.14.0
python3 -m unittest -v
python3 experiment.py
python3 experiment.py --verify
```

The normal benchmark measures message traces. The verification run performs the 3,000 seed-zero shifting tasks on the existing SQLite runtime in fresh batches of 100. The vocabulary continues across batches. All 3,000 answers passed readback checks, including 2,321 tasks using a shortcut. The temporary agent directories contain their local language.md copies. The checked-in example is a snapshot, not the canonical A0/1 dictionary.

## How it works

1. A rule-based detector sees a successful-path request trace. Only extraction followed by posting from the extracted record is eligible. It replaces a matching numeric suffix with a parameter. Arbitrary programs, nested macros, user data and completion commands cannot become rules.
2. At each 100-task boundary, two distinct publishers must each have seen the pattern at least three times in that window. The registry validates the allowed form and round-trips two boundary values through the A0/1 codec. It estimates whether one more similar window would cover proposal and distribution costs. This is a heuristic. The final report counts actual modeled costs separately.
3. The host distributes a new numbered snapshot to every active adapter when the dictionary changes. At most eight shortcuts coexist. Two unused windows trigger retirement. IDs are never reused in a run. A stale adapter or edited local snapshot cannot expand a shortcut. A new agent receives the current active dictionary. Every expansion must exactly match the original commands before dispatch.
4. The frozen variant stops changing after 300 tasks. Base uses no extension. The evolving variant updates through task 2,900. The registry is in memory. Restarting it requires a fresh isolated run.

## Measurement and limits

Twenty matched seeds, three workloads and three policies give 540,000 modeled task executions. Stable uses three recurring patterns. Shift changes the three patterns every 1,000 tasks. Both have 15% one-offs by probability. Unique creates a fresh path every time. Each run replaces one agent before tasks 751, 1501 and 2251.

Each message is tokenized separately with o200k_base. The total counts outbound requests, base manual copies, extension setup for newcomers, two proposal messages per candidate, validation request and acknowledgment, and complete active rule snapshots per recipient on each update. Reusable manual sections are charged once per installation. Local validation, disk I/O, model reasoning, version transport metadata, replies, and external API charges are outside the estimate. These counts model text transfer, not measured LLM billing or speed.

Agents use scripted pattern mining and a host-managed approval rule. They learn which paths and operations to abbreviate inside a fixed grammar. This experiment does not test invention of new operations or LLM understanding. A useful next control is a generic parameterized command for every extraction and post pair, so a learned shortcut must beat a simpler hand-designed syntax.
