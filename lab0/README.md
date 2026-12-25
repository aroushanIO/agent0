# Layer 0 · Can shared meaning emerge?

Four independent learners get a single shared cell, no dictionary and no English. The experiment gives them the channel and a joint goal. They learn which marks to use. [Read the observer log](RESULTS.md).

## Run from the repository root

```sh
cd lab0
python3 -m pip install numpy==2.3.5
python3 -m unittest -v
python3 world.py > RESULTS.md
```

Tested with Python 3.12. No API keys, model weights or POOL runtime required.

## Information boundary

1. Draw two distinct agents at random. Each can play either role.
2. Only the writer sees a uniform target from eight possibilities. It chooses one cell value. Zero leaves the cell blank.
3. The reader sees only the cell and guesses one of eight targets.
4. Both get a single success bit. Reset the cell. Only the agents’ private policy tables persist.

Each update uses 128 independent rounds with the same pair. Each table starts uniform. A policy gradient update reinforces sampled choices using the shared reward minus the chance baseline. The learners never receive the other table, message interpretation, or a correction telling the reader which answer was right.

The passive observer can inspect targets and policies. It computes expected accuracy for all 12 directed pairs, tracks preferred marks, and measures how much knowing a mark reduces uncertainty about the target. The observer never sends feedback. The zero state is visible at a known time, so it can carry information. A channel that is always zero cannot.

## Efficiency question

At a fixed 512,000 encounters per world, three bits gave more successes during training and four gave higher final accuracy. These are nominal widths of the communication channel. NumPy uses larger integers internally. This experiment measures neither inference cost nor real network bytes.

A fixed three-bit encoding wins this simple task if a dictionary is available. The interesting use case is coordination without prior agreement. The agents still share target categories, timing, a reward and a channel. They have learned a signaling convention. Grammar, channel discovery and generalization to new tasks remain open questions.

## Next test

Give each target two independent attributes and allow two marks. Withhold some attribute combinations during training, then test those combinations without feedback. Compare against a lookup table and a fixed compositional code. This tests whether parts of a signal can be reused for unfamiliar targets.
