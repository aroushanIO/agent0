# Grove observer log

Five seeds per condition. Each seed has four agents and 512,000 two-visit episodes. Scores are exact expectations under the learned policies averaged across seeds.

| Training condition | Spring found | Cue shuffled | Dawn fruit | Team return |
|---|---:|---:|---:|---:|
| team | 99.71% | 49.94% | 0.0949 | 1.0921 |
| private | 49.91% | 49.90% | 0.1482 | 0.6474 |
| restore | 49.91% | 49.91% | 0.1482 | 0.6474 |

## Development under shared rewards

| Episodes | Spring found | Cue shuffled | Dawn fruit | Team return |
|---:|---:|---:|---:|---:|
| 0 | 14.29% | 14.29% | 0.0429 | 0.2224 |
| 32000 | 50.76% | 40.94% | 0.0601 | 0.5772 |
| 64000 | 92.38% | 48.75% | 0.0800 | 1.0051 |
| 128000 | 98.16% | 49.66% | 0.0873 | 1.0693 |
| 256000 | 99.33% | 49.87% | 0.0930 | 1.0864 |
| 512000 | 99.71% | 49.94% | 0.0949 | 1.0921 |

## One intervention in each world

Start with tree A bare. For each private cue, identify the most likely resulting scene across dawn agents. Then impose that scene on dusk agents and measure their digging choices. Only the visible trees vary. The last column averages over all initial conditions.

| Seed | Flowing spring | Bare at dusk | Scene probability | Dig left | Dig right | Overall success |
|---|---|---|---:|---:|---:|---:|
| 0 | Left | AB | 99.82% | 99.93% | 0.02% | 99.71% |
| 0 | Right | AC | 99.16% | 0.02% | 99.91% | 99.71% |
| 1 | Left | A | 99.81% | 99.84% | 0.05% | 99.67% |
| 1 | Right | AB | 98.04% | 0.02% | 99.92% | 99.67% |
| 2 | Left | AB | 50.20% | 99.87% | 0.04% | 99.73% |
| 2 | Right | A | 99.65% | 0.04% | 99.83% | 99.73% |
| 3 | Left | AB | 98.88% | 99.92% | 0.02% | 99.74% |
| 3 | Right | AC | 99.84% | 0.02% | 99.92% | 99.74% |
| 4 | Left | AC | 74.68% | 99.91% | 0.02% | 99.72% |
| 4 | Right | AB | 99.20% | 0.02% | 99.93% | 99.72% |

## Unseen disturbance after training

Each extra visitor attempts to harvest one uniformly random tree, with replacement. A bare tree stays bare. Policies remain frozen.

| Extra visitors | Spring found |
|---:|---:|
| 0 | 99.71% |
| 1 | 53.26% |
| 2 | 32.84% |
| 3 | 23.33% |
| 4 | 18.75% |
| 5 | 16.50% |
