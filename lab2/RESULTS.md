# Experiment 003 · Measurements

Each learned row averages 20 seeded worlds. Wire bits count packed binary or UTF-8 payloads. Text tokens use o200k_base for one standalone command at a time. A bit string shown to a language model is a string of digits.

## Uniform demand

| Payload | Wire bits / command | Text tokens / command |
|---|---:|---:|
| English | 32.0000 | 1.0000 |
| Fixed binary | 3.0000 | 1.0000 |
| Huffman | 3.0000 | 1.0000 |
| Learned | 3.0000 | 1.0000 |

- Entropy is 3.0000 bits. 20/20 learned codes match Huffman length.
- Mean decoding accuracy went from 11.67% on balanced targets to 100.00% on this workload. Final range 100.00% to 100.00%.
- Payload savings are 90.62% against English and 0.00% against fixed binary.
- Learning used 71,261 simulated messages and 219,313 payload bits per world on average. Mean training accuracy was 79.90%.
- Recovering the extra training payload against English at unchanged frequencies takes 7,563 further commands.
- The training payload is never recovered against fixed binary at unchanged frequencies.
- The training payload is never recovered against Huffman at unchanged frequencies.

### Seed audit

| Seed | Accuracy | Bits | Tokens | Training bits |
|---|---:|---:|---:|---:|
| 0 | 100.00% | 3.00 | 1.00 | 226,092 |
| 1 | 100.00% | 3.00 | 1.00 | 183,036 |
| 2 | 100.00% | 3.00 | 1.00 | 235,320 |
| 3 | 100.00% | 3.00 | 1.00 | 192,588 |
| 4 | 100.00% | 3.00 | 1.00 | 229,104 |
| 5 | 100.00% | 3.00 | 1.00 | 206,208 |
| 6 | 100.00% | 3.00 | 1.00 | 226,812 |
| 7 | 100.00% | 3.00 | 1.00 | 178,440 |
| 8 | 100.00% | 3.00 | 1.00 | 283,824 |
| 9 | 100.00% | 3.00 | 1.00 | 170,988 |
| 10 | 100.00% | 3.00 | 1.00 | 246,432 |
| 11 | 100.00% | 3.00 | 1.00 | 186,876 |
| 12 | 100.00% | 3.00 | 1.00 | 235,872 |
| 13 | 100.00% | 3.00 | 1.00 | 193,584 |
| 14 | 100.00% | 3.00 | 1.00 | 200,736 |
| 15 | 100.00% | 3.00 | 1.00 | 284,184 |
| 16 | 100.00% | 3.00 | 1.00 | 267,864 |
| 17 | 100.00% | 3.00 | 1.00 | 234,348 |
| 18 | 100.00% | 3.00 | 1.00 | 223,572 |
| 19 | 100.00% | 3.00 | 1.00 | 180,384 |

## Skewed demand

| Payload | Wire bits / command | Text tokens / command |
|---|---:|---:|
| English | 32.0000 | 1.0000 |
| Fixed binary | 3.0000 | 1.0000 |
| Huffman | 2.3800 | 1.2300 |
| Learned | 2.4170 | 1.1920 |

- Entropy is 2.3353 bits. 10/20 learned codes match Huffman length.
- Mean decoding accuracy went from 11.67% on balanced targets to 100.00% on this workload. Final range 100.00% to 100.00%.
- Payload savings are 92.45% against English and 19.43% against fixed binary.
- Learning used 513,965 simulated messages and 1,442,967 payload bits per world on average. Mean training accuracy was 97.18%.
- Recovering the extra training payload against English at unchanged frequencies takes 48,777 further commands.
- Recovering the extra training payload against fixed binary at unchanged frequencies takes 2,475,073 further commands.
- The training payload is never recovered against Huffman at unchanged frequencies.
- Reverse the frequencies without retraining and mean learned length becomes 4.4830 bits.

### Batching 100 commands into one text payload

All rows use 20 identical seeded shuffles of the same 100 actions. English uses single spaces. Binary strings are concatenated and decoded by prefix. No prompts, separators between binary codes or model calls.

| Representation | Mean tokens / batch |
|---|---:|
| English | 100.00 |
| Fixed binary | 100.00 |
| Huffman | 80.00 |
| Learned | 81.00 |

### Two learned dictionaries

| Action | Frequency | Fixed | Seed 0 | Seed 1 | Huffman |
|---|---:|---|---|---|---|
| left | 45% | `000` | `10` | `1` | `0` |
| right | 20% | `001` | `01` | `001` | `111` |
| up | 12% | `010` | `111` | `010` | `101` |
| down | 8% | `011` | `000` | `0001` | `1101` |
| open | 6% | `100` | `001` | `0110` | `1100` |
| close | 4% | `101` | `1101` | `0000` | `1000` |
| wait | 3% | `110` | `11001` | `01110` | `10011` |
| stop | 2% | `111` | `11000` | `01111` | `10010` |

### Seed audit

| Seed | Accuracy | Bits | Tokens | Training bits |
|---|---:|---:|---:|---:|
| 0 | 100.00% | 2.49 | 1.09 | 1,432,500 |
| 1 | 100.00% | 2.38 | 1.23 | 1,405,236 |
| 2 | 100.00% | 2.38 | 1.23 | 1,442,376 |
| 3 | 100.00% | 2.39 | 1.15 | 1,400,556 |
| 4 | 100.00% | 2.49 | 1.09 | 1,479,216 |
| 5 | 100.00% | 2.40 | 1.23 | 1,437,720 |
| 6 | 100.00% | 2.49 | 1.09 | 1,441,980 |
| 7 | 100.00% | 2.50 | 1.15 | 1,418,256 |
| 8 | 100.00% | 2.38 | 1.23 | 1,515,000 |
| 9 | 100.00% | 2.38 | 1.23 | 1,411,512 |
| 10 | 100.00% | 2.38 | 1.23 | 1,480,380 |
| 11 | 100.00% | 2.38 | 1.23 | 1,392,840 |
| 12 | 100.00% | 2.38 | 1.23 | 1,435,776 |
| 13 | 100.00% | 2.40 | 1.35 | 1,422,960 |
| 14 | 100.00% | 2.49 | 1.09 | 1,442,520 |
| 15 | 100.00% | 2.50 | 1.15 | 1,520,808 |
| 16 | 100.00% | 2.38 | 1.23 | 1,461,348 |
| 17 | 100.00% | 2.39 | 1.15 | 1,456,872 |
| 18 | 100.00% | 2.38 | 1.23 | 1,464,816 |
| 19 | 100.00% | 2.38 | 1.23 | 1,396,668 |

