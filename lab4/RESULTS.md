# Experiment 005 · What happens after contact?

20 matched worlds per condition. Accuracy probes equally weight all 96 directed cross-group pairs and 16 targets unless specified. Within-group probes cover the other 36 directed pairs.

## Cross-group accuracy over time

| Condition | 0 | 60 | 240 | 600 | 1200 | 3000 | 6000 |
|---|---:|---:|---:|---:|---:|---:|---:|
| frozen | 3.91% | 3.91% | 3.91% | 3.91% | 3.91% | 3.91% | 3.91% |
| mix | 3.91% | 3.98% | 4.64% | 30.99% | 90.23% | 99.24% | 99.51% |
| listen | 3.91% | 30.49% | 79.30% | 94.48% | 97.78% | 98.23% | 98.18% |
| relay | 3.91% | 73.02% | 92.88% | 94.39% | 94.87% | 93.67% | 94.96% |
| unpaired | 3.91% | 6.90% | 5.90% | 6.56% | 6.80% | 6.39% | 7.43% |

## Final probes after 6,000 contacts

| Condition | Seen | Held out | Within group | Original entries retained | Perfect readers out of 12 |
|---|---:|---:|---:|---:|---:|
| frozen | 4.17% | 3.12% | 98.82% | 100.00% | 0.00 |
| mix | 99.93% | 98.23% | 99.44% | 30.63% | 10.80 |
| listen | 99.13% | 95.31% | 98.82% | 100.00% | 8.50 |
| relay | 97.93% | 86.04% | 98.82% | 100.00% | 6.65 |
| unpaired | 7.64% | 6.82% | 98.82% | 100.00% | 0.00 |

A perfect reader here means all incoming cross-group messages decode correctly for all 16 meanings, including any configured relay.

## Convergence without a translator

All 12 dictionaries became identical in 18 worlds. Of those, 9 matched an original dictionary and 9 differed from every initial dictionary. A new mapping need not imply a new grammar.

| Contacts | Within group | Across groups | Original entries retained | Mean distinct dictionaries |
|---:|---:|---:|---:|---:|
| 0 | 98.82% | 3.91% | 100.00% | 3.40 |
| 60 | 98.14% | 3.98% | 99.17% | 3.75 |
| 240 | 94.11% | 4.64% | 95.96% | 4.70 |
| 600 | 48.87% | 30.99% | 55.34% | 10.55 |
| 1200 | 89.51% | 90.23% | 30.23% | 3.15 |
| 3000 | 99.17% | 99.24% | 30.63% | 1.20 |
| 6000 | 99.44% | 99.51% | 30.63% | 1.15 |

## Actual cross-group traffic during adaptation

These totals pool observed deliveries, including early mistakes, on the 12 training targets. Costs count four bits per two-symbol word or label and exclude metadata, local compute and within-group traffic.

| Condition | Correct / attempts | Accuracy | Bits / attempt | Bits / correct delivery |
|---|---:|---:|---:|---:|
| frozen | 3,595 / 87,114 | 4.13% | 4 | 96.93 |
| mix | 75,779 / 87,114 | 86.99% | 8 | 9.20 |
| listen | 84,268 / 87,114 | 96.73% | 8 | 8.27 |
| relay | 84,369 / 87,114 | 96.85% | 12 | 12.39 |
| unpaired | 5,323 / 87,114 | 6.11% | 12 | 196.39 |

## Example · World 0

One representative per group, agents 0, 4 and 8. The relay translates the original A word into B. The last column shows agent 0 after mixing in the separate no-relay condition. Bold meanings were withheld.

| Meaning | A | B | C | A to B relay | Mixed |
|---|---|---|---|---|---|
| **00** | 30 | 21 | 13 | 21 | 21 |
| 01 | 00 | 22 | 33 | 22 | 22 |
| 02 | 20 | 23 | 03 | 23 | 23 |
| 03 | 10 | 20 | 23 | 20 | 20 |
| 10 | 31 | 11 | 10 | 11 | 11 |
| **11** | 01 | 12 | 30 | 12 | 12 |
| 12 | 21 | 13 | 00 | 13 | 13 |
| 13 | 11 | 10 | 20 | 10 | 10 |
| 20 | 33 | 01 | 12 | 01 | 01 |
| 21 | 03 | 02 | 32 | 02 | 02 |
| **22** | 23 | 03 | 02 | 03 | 03 |
| 23 | 13 | 00 | 22 | 00 | 00 |
| 30 | 32 | 31 | 11 | 31 | 31 |
| 31 | 02 | 32 | 31 | 32 | 32 |
| 32 | 22 | 33 | 01 | 33 | 33 |
| **33** | 12 | 30 | 21 | 30 | 30 |

## Seed audit · final cross-group accuracy

| Seed | Initial dictionaries | Final mixed dictionaries | frozen | mix | listen | relay | unpaired |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3 | 1 | 0.00% | 100.00% | 100.00% | 100.00% | 5.21% |
| 1 | 4 | 1 | 4.17% | 100.00% | 96.61% | 84.11% | 5.21% |
| 2 | 3 | 1 | 8.33% | 100.00% | 98.44% | 96.88% | 16.67% |
| 3 | 4 | 1 | 8.33% | 100.00% | 96.61% | 77.60% | 4.69% |
| 4 | 5 | 1 | 10.42% | 100.00% | 95.64% | 91.67% | 10.68% |
| 5 | 3 | 1 | 0.00% | 100.00% | 97.40% | 93.75% | 5.21% |
| 6 | 3 | 1 | 2.08% | 100.00% | 100.00% | 84.38% | 6.25% |
| 7 | 4 | 1 | 6.77% | 100.00% | 94.21% | 90.62% | 7.29% |
| 8 | 3 | 1 | 2.08% | 100.00% | 99.48% | 100.00% | 10.42% |
| 9 | 3 | 1 | 4.17% | 100.00% | 100.00% | 100.00% | 7.29% |
| 10 | 3 | 3 | 4.17% | 95.83% | 99.48% | 100.00% | 6.25% |
| 11 | 3 | 1 | 0.00% | 100.00% | 98.44% | 100.00% | 6.25% |
| 12 | 3 | 1 | 0.00% | 100.00% | 100.00% | 100.00% | 7.29% |
| 13 | 3 | 2 | 4.17% | 94.27% | 98.96% | 100.00% | 3.12% |
| 14 | 3 | 1 | 2.08% | 100.00% | 100.00% | 100.00% | 11.46% |
| 15 | 3 | 1 | 2.08% | 100.00% | 100.00% | 100.00% | 8.33% |
| 16 | 4 | 1 | 8.85% | 100.00% | 98.44% | 96.88% | 7.29% |
| 17 | 4 | 1 | 2.08% | 100.00% | 94.92% | 91.67% | 9.38% |
| 18 | 3 | 1 | 2.08% | 100.00% | 100.00% | 100.00% | 6.25% |
| 19 | 4 | 1 | 6.25% | 100.00% | 94.92% | 91.67% | 4.17% |
