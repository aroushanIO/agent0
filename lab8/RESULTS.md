# Experiment 009 · Retaining a dictionary

Two providers, four consecutive batches of 25 jobs per main thread. Text counts below average the total for a 100-job thread across both providers. Worker times pool eight browser observations per main condition.

| Condition | Correct | Job list only | Input | Output | Visible total | Tokens / correct | Full replay | Median wait per batch |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| JSON tuples | 200/200 | 700 | 3571 | 204 | 3775 | 37.75 | 9446 | 4.51 s |
| M1 repeated | 200/200 | 496 | 3455 | 204 | 3659 | 36.59 | 9120 | 5.08 s |
| M1 persistent | 200/200 | 496 | 3371 | 204 | 3575 | 35.75 | 8970 | 4.39 s |
| Selected field | 200/200 | 1287 | 1523 | 204 | 1727 | 17.27 | 4327 | 4.16 s |

Job list only excludes the shared data and instructions. Visible total counts new user text and answer payloads once. Full replay additionally counts every earlier prompt and answer once at each subsequent turn in that thread. Neither is a billing receipt.

Selected field combines data and jobs in one list. Its job list column includes the selected arrays. Two Gemini replies showed extra collapsed code controls, excluded from answer text counts.

Compared with JSON tuples, persistence reduced the following modeled counts.

- Job list by 29.14%
- Visible total by 5.30%
- Full replay by 5.04%

Compared with M1 repeated, persistence reduced the following modeled counts.

- Job list by 0.00%
- Visible total by 2.30%
- Full replay by 1.64%

Selected field vs JSON tuples used 54.25% fewer visible tokens and finished sooner in 7/8 matched observations.

Selected field vs M1 persistent used 51.69% fewer visible tokens and finished sooner in 7/8 matched observations.

## Timing by provider

| Service | Format | Correct | Median wait | Mean wait | Total wait |
|---|---|---:|---:|---:|---:|
| Gemini | JSON tuples | 100/100 | 5.73 s | 6.05 s | 24.20 s |
| Gemini | M1 repeated | 100/100 | 5.08 s | 5.27 s | 21.09 s |
| Gemini | M1 persistent | 100/100 | 5.48 s | 5.79 s | 23.15 s |
| Gemini | M1 newcomer | 25/25 | 5.58 s | 5.58 s | 5.58 s |
| Gemini | Selected field | 100/100 | 5.47 s | 5.33 s | 21.30 s |
| Claude | JSON tuples | 100/100 | 3.91 s | 4.19 s | 16.76 s |
| Claude | M1 repeated | 100/100 | 5.08 s | 5.25 s | 21.00 s |
| Claude | M1 persistent | 100/100 | 4.13 s | 4.64 s | 18.55 s |
| Claude | M1 newcomer | 25/25 | 7.35 s | 7.35 s | 7.35 s |
| Claude | Selected field | 100/100 | 3.04 s | 3.27 s | 13.10 s |

## Dynamic update and onboarding

| Persistent checkpoint | Correct | Mean new input tokens |
|---|---:|---:|
| Initial dictionary | 50/50 | 861 |
| No reminder | 50/50 | 826 |
| Two new definitions | 50/50 | 854 |
| No reminder | 50/50 | 830 |
| Fresh thread with all definitions | 50/50 | 870 |

## Matched timing comparisons

- Persistent finished sooner than JSON tuples in 3/8 provider and batch pairs.
- Persistent finished sooner than M1 repeated in 7/8 provider and batch pairs.

Elapsed times include UI overhead. The sample cannot establish a speed advantage. [Method and limitations](README.md)
