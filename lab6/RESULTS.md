# Experiment 007 · Cost of a changing dictionary

Mean tokens over 20 seeds, each with 3,000 tasks, six active adapters and three replacements. Each row includes nine base dictionary copies. Net savings compare against base in the same workload.

| Workload | Policy | Requests | Base copies | Onboarding | Proposals + checks | Updates | Total | Savings | Uses |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shift | base | 200,618.4 | 4,032 | 0.0 | 0.0 | 0.0 | 204,650.4 | 0.00% | 0.0 |
| shift | fixed | 192,698.0 | 4,032 | 642.0 | 146.0 | 348.0 | 197,866.0 | 3.32% | 766.5 |
| shift | evolving | 171,249.5 | 4,032 | 646.0 | 446.0 | 2,454.0 | 178,827.5 | 12.62% | 2,298.6 |
| stable | base | 198,358.0 | 4,032 | 0.0 | 0.0 | 0.0 | 202,390.0 | 0.00% | 0.0 |
| stable | fixed | 167,773.1 | 4,032 | 642.0 | 146.0 | 348.0 | 172,941.1 | 14.55% | 2,466.2 |
| stable | evolving | 167,773.1 | 4,032 | 642.0 | 146.0 | 348.0 | 172,941.1 | 14.55% | 2,466.2 |
| unique | base | 206,013.0 | 4,032 | 0.0 | 0.0 | 0.0 | 210,045.0 | 0.00% | 0.0 |
| unique | fixed | 206,013.0 | 4,032 | 477.0 | 0.0 | 0.0 | 210,522.0 | -0.23% | 0.0 |
| unique | evolving | 206,013.0 | 4,032 | 477.0 | 0.0 | 0.0 | 210,522.0 | -0.23% | 0.0 |

## Seed 0 · shifting demand

| Tasks | Cumulative uses | Active rules | Tokens so far |
|---:|---:|---:|---:|
| 1000 | 774 | 3 | 54629 |
| 2000 | 1540 | 3 | 116361 |
| 3000 | 2321 | 3 | 178509 |

| After task | Event | ID | First request | Second request |
|---:|---|---|---|---|
| 100 | add | `^1` | `. a$ sales.daily.net v$` | `@ t$ v$ s` |
| 100 | add | `^2` | `. a$ inventory.stock.available v$` | `@ t$ v$ l` |
| 100 | add | `^3` | `. a$ users.active.weekly v$` | `@ t$ v$ n` |
| 1100 | add | `^4` | `. a$ support.open.cases v$` | `@ t$ v$ n` |
| 1100 | add | `^5` | `. a$ energy.daily.kwh v$` | `@ t$ v$ s` |
| 1100 | add | `^6` | `. a$ delivery.minutes.elapsed v$` | `@ t$ v$ h` |
| 1200 | retire | `^1` | `. a$ sales.daily.net v$` | `@ t$ v$ s` |
| 1200 | retire | `^2` | `. a$ inventory.stock.available v$` | `@ t$ v$ l` |
| 1200 | retire | `^3` | `. a$ users.active.weekly v$` | `@ t$ v$ n` |
| 2100 | add | `^7` | `. a$ orders.line.quantity v$` | `@ t$ v$ s` |
| 2100 | add | `^8` | `. a$ traffic.hourly.visits v$` | `@ t$ v$ l` |
| 2100 | add | `^9` | `. a$ billing.charges.cents v$` | `@ t$ v$ h` |
| 2200 | retire | `^4` | `. a$ support.open.cases v$` | `@ t$ v$ n` |
| 2200 | retire | `^5` | `. a$ energy.daily.kwh v$` | `@ t$ v$ s` |
| 2200 | retire | `^6` | `. a$ delivery.minutes.elapsed v$` | `@ t$ v$ h` |
