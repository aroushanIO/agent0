# Experiment 004 · Observer report

20 matched seeds per row. Equal weighting of each eligible target and ordered pair at checkpoints. Uniform random guessing scores 6.25%.

## Can agents interpret unseen pairs?

After 2,400 exchanges with 64 examples of memory per listener. The last columns describe individual agent dictionaries at episode 3,000 in the matched clean runs.

| Learner | Training pairs | Held out | Perfect held-out worlds | Mean words | Systematic dictionaries |
|---|---:|---:|---:|---:|---:|
| table | 51.70% | 8.02% | 0/20 | 10.74 | 0.00% |
| unique | 75.21% | 13.96% | 0/20 | 16.00 | 0.00% |
| additive | 19.76% | 21.35% | 0/20 | 3.25 | 0.00% |
| distinct | 100.00% | 100.00% | 20/20 | 16.00 | 100.00% |
| structured | 100.00% | 100.00% | 20/20 | 16.00 | 100.00% |

## Turnover and interference

Newcomer columns probe both directions with the replacement on training pairs. Delivery measures actual success over the last 600 exchanges. Final probes on training pairs use clean messages after noisy or clean training.

| Learner | Memory | Arrival | +100 | +600 | Noisy delivery | After noise | Clean control |
|---|---:|---:|---:|---:|---:|---:|---:|
| table | 64 | 7.08% | 38.12% | 51.11% | 55.92% | 48.30% | 55.62% |
| unique | 64 | 8.06% | 60.42% | 74.03% | 79.45% | 72.08% | 77.57% |
| additive | 64 | 5.28% | 16.11% | 19.58% | 20.38% | 19.55% | 19.90% |
| distinct | 64 | 6.67% | 98.89% | 100.00% | 89.43% | 100.00% | 100.00% |
| structured | 64 | 6.67% | 100.00% | 100.00% | 89.75% | 100.00% | 100.00% |
| distinct | 16 | 6.25% | 59.72% | 60.69% | 64.82% | 34.03% | 69.86% |
| distinct | 256 | 6.25% | 88.75% | 97.36% | 89.47% | 99.03% | 98.89% |
| structured | 16 | 5.14% | 87.36% | 82.50% | 83.64% | 69.79% | 85.21% |
| structured | 256 | 6.67% | 100.00% | 100.00% | 89.75% | 100.00% | 100.00% |

## Adaptation of the distinct learner with 64 examples

- After 900 exchanges, accuracy on the six expansion pairs was 92.92%.
- After 1000 exchanges, accuracy on the six expansion pairs was 88.47%.
- After 1800 exchanges, accuracy on the six expansion pairs was 100.00%.

Replaying the first 2,400 reliable exchanges with a one-word repeat cache cost 3.335 bits per message, saving 16.63% against four raw bits. First-try accuracy was 97.22%. Feedback labels and transport headers are excluded.

At the clean endpoint, pairing every sender with readers from different seeds gave 6.09% across all 16 meanings. These comparisons reuse the same worlds.

## Dictionary of agent 0 in world 0

Rows vary the first attribute and columns vary the second. Bold entries were never training targets.

| | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 0 | **00** | 03 | 01 | 02 |
| 1 | 30 | **33** | 31 | 32 |
| 2 | 20 | 23 | **21** | 22 |
| 3 | 10 | 13 | 11 | **12** |

## Seed audit for the distinct learner, memory 64

| Seed | Held out at 2400 | Newcomer +100 | Noisy delivery |
|---|---:|---:|---:|
| 0 | 100.00% | 100.00% | 90.67% |
| 1 | 100.00% | 100.00% | 88.17% |
| 2 | 100.00% | 94.44% | 84.50% |
| 3 | 100.00% | 100.00% | 89.00% |
| 4 | 100.00% | 100.00% | 89.50% |
| 5 | 100.00% | 100.00% | 89.00% |
| 6 | 100.00% | 100.00% | 90.33% |
| 7 | 100.00% | 100.00% | 88.17% |
| 8 | 100.00% | 100.00% | 89.50% |
| 9 | 100.00% | 100.00% | 90.00% |
| 10 | 100.00% | 100.00% | 90.50% |
| 11 | 100.00% | 100.00% | 89.33% |
| 12 | 100.00% | 83.33% | 91.33% |
| 13 | 100.00% | 100.00% | 90.17% |
| 14 | 100.00% | 100.00% | 88.33% |
| 15 | 100.00% | 100.00% | 91.83% |
| 16 | 100.00% | 100.00% | 90.67% |
| 17 | 100.00% | 100.00% | 88.00% |
| 18 | 100.00% | 100.00% | 90.33% |
| 19 | 100.00% | 100.00% | 89.33% |
