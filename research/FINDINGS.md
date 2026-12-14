# Agent0 research notes

Agent0 has two prototypes. The original POOL interpreter explores shared memory and task handoffs. A0 explores compact, executable instructions with an agreed operation dictionary. The experiments here concern the second prototype.

## Preliminary results

| Experiment | Comparison | Result |
|---|---|---|
| 036 offline | 100 English-named instructions and equivalent A0 messages with matching inputs and replies | A0 used 8,754 bytes vs. 15,932, including two dictionary handshakes. A0 used 3,390 vs. 4,583 estimated text tokens with o200k_base. |
| 036 live | Gemini 3.5 Flash-Lite directly solves 100 English tasks and 100 equivalent A0 tasks. The A0 dictionary is sent in every request. | English 50/100 correct and 9,400 provider tokens. A0 0/100 and 18,449 tokens. Both returned 100 valid JSON objects. |
| 037 live | Gemini emits one named plan per family. A deterministic A0 adapter executes each plan on 10 inputs. | 10/10 exact plans, 100/100 correct outputs, 10 API calls and 1,619 provider tokens. |
| 038 live | Repeat with 10 new instruction families and 100 new inputs. Compare direct English using an explicit scalar output contract with the hybrid. | English 79/100, 100 calls and 9,296 provider tokens. Hybrid 100/100, 10 calls and 1,613 provider tokens. |

Experiment 038 reduced observed model tokens by **82.65%** and produced **21 more correct results** on this suite. It jointly changed planning frequency and the execution mechanism. Compact wire syntax alone cannot explain the model-token savings. The first input in each family cost 843 tokens in the English arm versus 1,613 tokens for the ten hybrid plans. English got 9/10 correct and the hybrid got 10/10. Those inputs are a subset of the same benchmark, not an independent sample of unrelated tasks.

Experiment 036 also showed that JSON validity is a poor proxy for completing the task. Many A0 replies echoed the request frame under the result key. The Python adapter executed all 100 corresponding programs correctly in the offline test.

## Reproduce the benchmark

The [runners](reusable-plans/) use synthetic data and the runtime's numeric and word profiles. Start with the offline fixture from the repository root:

```sh
cd research/reusable-plans
python3 repeat038.py --output fixture-038
```

The fixture checks the reference outputs and the execution path using known plans. It makes zero API calls. `python3 suite.py` reproduces the offline wire comparison. Install `tiktoken` separately if the estimated text-token columns are needed.

The live runner requires `GEMINI_API_KEY` and `A0_GEMINI_MODEL` in the environment. Run `python3 repeat038.py --live --output live-038` with an approved call budget. It makes up to 110 API calls with no automatic retries. Never place secrets in source files. The runner writes responses, scores, plans, and provider-reported usage to the output directory.

This repository contains the code and aggregate results. Before releasing a paper, archive the original sanitized Colab traces, timestamps, returned model identifiers where available, and dependency versions. A fresh live run can produce different outputs.

[Next experiment and publication plan](PROTOCOL.md)
