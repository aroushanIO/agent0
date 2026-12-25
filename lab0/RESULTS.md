# Observer log

Each row averages five isolated worlds. Columns show expected accuracy after the indicated number of encounters. The last column counts actual successes across training.

| Fixed bits | 0 | 12800 | 64000 | 128000 | 256000 | 512000 | Whole run |
|---|---|---|---|---|---|---|---|
| 2 | 12.50% | 12.54% | 16.43% | 46.78% | 49.42% | 49.78% | 42.95% |
| 3 | 12.50% | 12.52% | 12.82% | 32.66% | 88.42% | 92.60% | 67.53% |
| 4 | 12.50% | 12.51% | 12.58% | 12.86% | 60.50% | 97.90% | 55.56% |

## Four-bit worlds

Each column T0–T7 is a private target. Entries show the most likely emitted cell value in hexadecimal, pooled across writers. Zero means leaving the cell blank. MI measures mutual information in bits between the target and the emitted value.

| Seed | Accuracy | MI | T0 | T1 | T2 | T3 | T4 | T5 | T6 | T7 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 99.21% | 2.967 | 5 | C | 0 | E | 7 | 2 | D | F |
| 1 | 99.08% | 2.961 | E | 6 | 9 | B | 5 | 2 | F | C |
| 2 | 99.09% | 2.963 | D | 6 | 8 | B | 1 | 5 | F | 2 |
| 3 | 99.13% | 2.964 | 7 | 3 | 2 | 0 | 6 | 4 | C | F |
| 4 | 92.98% | 2.814 | C | 4 | 9 | 1 | A | 8 | 0 | F |

## How a mark gains meaning

Seed 0, target T2. The observer reads the learned distributions without communicating with either agent. Ties at initialization have no preferred mark.

| Encounters | Most likely mark | Probability | MI across all targets |
|---|---|---|---|
| 0 | tie | 6.25% | 0.000 |
| 12800 | B | 6.48% | 0.000 |
| 64000 | 0 | 7.76% | 0.004 |
| 128000 | 0 | 9.10% | 0.017 |
| 256000 | 0 | 90.30% | 2.015 |
| 512000 | 0 | 99.60% | 2.967 |

## Controls

- Channel held blank throughout training and evaluation, seed 0 — 12.50%.
- Marks independent of target, preserving writer frequencies — 12.50%.
- Writers paired with readers from other worlds — 16.00% across 20 ordered world pairs, excluding same-index agents. These comparisons reuse five worlds.
- A predefined three-bit binary code can represent all eight targets perfectly from the first encounter. It requires agreement in advance.
