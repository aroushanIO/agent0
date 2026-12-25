# Experiment 010 · Offline results

1,000 records, 400 questions, 30 expected abstentions. Context counts exclude the prompt and answer.

| Route | Correct | Precision | Recall | All evidence | Wrong values | False abstentions | Mean tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| full | 400/400 | 0.17% | 100.00% | 400/400 | 0 | 0 | 41,270.00 |
| lsa5 | 373/400 | 33.15% | 96.09% | 373/400 | 0 | 27 | 215.91 |
| case5 | 373/400 | 33.15% | 96.09% | 373/400 | 0 | 27 | 215.91 |
| sql | 400/400 | 100.00% | 100.00% | 400/400 | 0 | 0 | 67.05 |
| sql-small | 400/400 | 100.00% | 100.00% | 400/400 | 0 | 0 | 43.88 |
| links | 380/400 | 100.00% | 97.10% | 380/400 | 0 | 20 | 42.62 |
| checked | 400/400 | 100.00% | 100.00% | 400/400 | 0 | 0 | 43.88 |

## Local timing

Warm retrieval and JSON serialization in milliseconds. Three shuffled passes per route, 1,200 observations each. Excludes model calls, tokenization, index construction and network time.

| Route | Median ms | P95 ms |
|---|---:|---:|
| full | 2.3220 | 3.8737 |
| lsa5 | 0.5979 | 1.0653 |
| case5 | 0.5650 | 1.0282 |
| sql | 0.0221 | 0.0552 |
| sql-small | 0.0228 | 0.0524 |
| links | 0.0291 | 0.0670 |
| checked | 0.0302 | 0.0714 |
