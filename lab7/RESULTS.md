# Experiment 008 · Cross-provider results

Scores and visible text counts are recomputed from [the synthetic traces](traces.json). Provider billing and internal reasoning tokens are unavailable.

| Format | Correct | Mean handoff | Mean visible total | Change vs English | Mean worker wait |
|---|---:|---:|---:|---:|---:|
| English | 16/16 | 135.0 | 647.0 | +0.00% | 3.96 s |
| JSON | 16/16 | 117.0 | 625.0 | -3.40% | 4.52 s |
| A0/1 | 16/16 | 129.0 | 703.0 | +8.66% | 3.68 s |
| A0/1 + M1 | 16/16 | 61.0 | 640.0 | -1.08% | 4.70 s |

## Each direction

| Format | Sender → receiver | Correct | Dispatch input | Handoff | Worker input | Worker output | Total | Worker ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| English | Gemini → Claude | 8/8 | 113 | 131 | 361 | 34 | 639 | 3773 |
| English | Claude → Gemini | 8/8 | 113 | 139 | 369 | 34 | 655 | 4154 |
| JSON | Gemini → Claude | 8/8 | 127 | 117 | 347 | 34 | 625 | 4096 |
| JSON | Claude → Gemini | 8/8 | 127 | 117 | 347 | 34 | 625 | 4937 |
| A0/1 | Gemini → Claude | 8/8 | 143 | 129 | 397 | 34 | 703 | 4079 |
| A0/1 | Claude → Gemini | 8/8 | 143 | 129 | 397 | 34 | 703 | 3285 |
| A0/1 + M1 | Gemini → Claude | 8/8 | 185 | 61 | 360 | 34 | 640 | 4582 |
| A0/1 + M1 | Claude → Gemini | 8/8 | 185 | 61 | 360 | 34 | 640 | 4811 |

The worker input includes the original handoff. The total counts it once on output and once on receipt. Times measure the worker UI only. See [method and limitations](README.md).
