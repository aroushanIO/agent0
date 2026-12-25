# Experiment 008 · Claude and Gemini exchange work

[Scores](RESULTS.md) · [Synthetic prompts and responses](traces.json) · [Replay](score.py)

**JSON used the fewest visible tokens for a fresh pair of agents. The M1 dictionary gave the shortest handoff.** This small browser pilot compares the two costs separately.

## Live procedure

Sixteen fresh chat threads, eight dispatches and eight worker calls, were run in the Gemini and Claude web apps. The visible selectors showed Hydrogen in Gemini and Opus 5.5 High in Claude. These are interface labels. The test has no pinned API versions or sampling settings. GPT was unavailable for this run. No paid API calls were used.

1. Each service received the same ordered eight jobs once per format. Dispatchers saw IDs, field names and operations, with no numbers to calculate. Formats ran in the order English, compact JSON, A0/1, A0/1 with M1.
2. Each dispatched code block was passed unchanged, excluding the fence and outer whitespace, into a fresh worker thread on the other service. Workers received the same three arrays per record in every trial and a common JSON answer format. They ran in reverse format order. The prompts contain the task-specific syntax where needed.
3. Six jobs match shortcuts from [Experiment 007](../lab6/language.md). Two require fallback to standard A0/1. M1 used an existing dictionary snapshot. No vocabulary evolved during these trials. Each provider used all six shortcuts correctly. All eight batches returned on the first attempt, with no submitted prompt retries.
4. A Python oracle computes the correct answer independently for every record. Replay checks that the cross-provider handoff is preserved, expands actual M1 commands with the Experiment 007 adapter, verifies the requested operations, then posts and completes each job through A0/1 and SQLite. English is checked for the expected ID, path and operation words in each recorded line and mapped to the reference commands. JSON is checked against the expected ordered objects. The workers interpreted messages in chat. The database check ran afterwards, outside the timed interaction.

There were eight unique tasks, repeated in four formats and two directions. The 64 answers are correlated. This is a format compliance and arithmetic pilot, not a population estimate. Fresh chats do not establish that provider-level personalization was disabled.

## What is counted

Use o200k_base as a common text-length measure across services. Count the dispatcher prompt, delivered message, worker prompt including the message, and worker answer. Code fences, surrounding UI text, hidden system instructions, provider-specific tokens, reasoning, cached inputs, and tool overhead are excluded. These are comparable estimates of visible text. No API usage receipt, dollar cost or true inference speed is available.

Worker time runs from sending the prompt until the interface displays a completed response control. This includes UI, network and orchestration overhead, with both services running concurrently. Only two worker observations per format exist. Dispatcher elapsed fields are delayed collection times, excluded from latency comparisons. End-to-end timing cannot be inferred. Keys g and c stand for Gemini and Claude. Worker prompts and answers are indexed by the receiving service.

## Why the shortest message lost

M1 saved 56 tokens per handoff relative to JSON. The same text was emitted and received, saving 112 tokens. The two M1 prompts used 127 more tokens outside that message. The resulting net increase was 15 tokens per eight-job batch. The break-even question is whether adapters can reuse those instructions. Under the hypothetical assumption that the extra 127 tokens are paid just once, two identical batches would save 97 tokens relative to JSON. That is a projection. Chat history can be charged again, and the marginal cost depends on the backend.

One useful follow-up is to compare against a shorter JSON schema, terser English and a persistent adapter across varied workloads, with provider usage receipts. The English instruction requested brief lines, but both dispatchers chose relatively verbose prose. The result is specific to these prompts.

## Reproduce offline

From the repository root, using Python 3.12 with access to the tokenizer download on first use, run

```sh
cd lab7
python3 -m pip install tiktoken==0.14.0
python3 -m unittest -v
python3 score.py
```

These commands verify the stored observations. They do not submit new messages. The JSON trace contains synthetic task material and timing only.
