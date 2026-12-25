# Experiment 004 · Can a community teach a code that generalizes?

[Observer report](RESULTS.md) · [Environment](evolve.py) · [Benchmark](bench.py)

Four simulated learners use two symbols drawn from a four-symbol alphabet. Each target has two attributes, each with four possible values. Think of a shape and a color. Only the sender sees the target before the guess. The environment reveals the correct pair to the listener afterwards, so each learner has a private stream of labeled examples. No agent reads another's dictionary. No central optimizer chooses a code.

## Reproduce

Tested on Python 3.12. Run from the repository root.

```sh
cd lab3
python3 -m pip install numpy==2.3.5 scipy==1.17.0
export OPENBLAS_NUM_THREADS=1
python3 -m unittest -v
python3 bench.py
python3 report.py > RESULTS.md
```

The benchmark writes intermediate NPZ files locally. The observer recomputes 20 clean runs for the cross-world check. Seeds 0–19 are matched across configurations. The nine configurations each run a clean and a noisy variant for 3,000 exchanges. Paired runs share a prefix, so these are not 360 independent samples.

## What changes over time

- Draw one of 12 ordered pairs uniformly each turn. Both agents can send or receive. Every 300 turns the favored meaning changes. Pick it with 60% probability, otherwise sample uniformly from the active set.
- Turns 1–900 use six off-diagonal pairs from the first three values on each axis. Turns 901–3,000 allow six more involving the fourth value. All 16 candidates exist from initialization. The fourth value can sometimes be inferred by elimination. The four diagonal pairs never enter training.
- Immediately after turn 1,800, replace agent 3 with a new learner. The newcomer gets no history. The +100 and +600 checkpoints count community exchanges, including those where it does not participate.
- During the last 600 turns, the noisy condition changes one randomly selected symbol with 10% probability per message. Even corrupted examples enter listener memory. Matched clean runs use identical targets and pair schedules.
- At checkpoints the observer tries every ordered pair on each meaning without feedback, noise or memory updates. The held-out score tests recombination inside the same world. The cross-world score uses all 16 targets and all agent pairings across the 380 ordered pairs of different clean worlds. These comparisons reuse worlds.

## What learners know

Each listener stores the last 16, 64 or 256 received examples. Counts expire when an example leaves the buffer. Each agent uses its own dictionary to send, then inverts it by nearest Hamming distance to receive. Private random tie breaks prevent a common starting order.

| Name | Learning rule |
|---|---|
| table | Independent counts for each target and symbol position |
| unique | Same counts with local one-to-one assignment across 16 messages |
| additive | Ridge regression from two one-hot attributes to both symbol positions |
| distinct | Same regression plus one-to-one assignment within each agent |
| structured | Explicitly require a separate bijection for each attribute and search both slot orders |

The distinct learner does not prescribe which slot denotes which attribute. It does assume factorized inputs, a two-position message, an alphabet matching attribute cardinality and a distinct code for every possible pair. A systematic dictionary uses all 16 messages and each position varies with just one attribute, in either order. We checked this separately from decoding accuracy. These assumptions and corrective labels make this a test of compositional generalization under constraints. It cannot establish spontaneous grammar from raw experience. The distinct variant was added after exploratory runs revealed message collisions. These are exploratory results.

## Reading the results

Compare the distinct and unique rows to isolate the benefit of attribute features. Compare distinct with additive to see the cost of allowing different meanings to collapse onto one message. Compare incoming noisy delivery with clean probes after noise to separate transmission errors from changes to learned dictionaries.

The four-bit messages have fixed length. As a separate transport check, replay the reliable prefix with one cached word per directed link. Send a one-bit flag for repetition or a flag and four payload bits for a change. Clear links involving the newcomer on replacement. This is a hand-written codec, not an evolved compression rule. The cost omits feedback, memory, headers, retries and learning. No LLM token savings are inferred.
