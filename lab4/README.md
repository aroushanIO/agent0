# Experiment 005 · When three communities meet

[Observer report](RESULTS.md) · [Simulator](contact.py) · [Learner from Experiment 004](../lab3/evolve.py)

Which helps more when communities start speaking to each other — adapting a shared code, learning to understand other dialects, or translating between them?

## Reproduce

From the repository root with Python 3.12, run

```sh
cd lab4
python3 -m pip install numpy==2.3.5 scipy==1.17.0
export OPENBLAS_NUM_THREADS=1
python3 -m unittest -v
python3 contact.py
python3 report.py > RESULTS.md
```

The benchmark writes a local runs.json file with all checkpoints and dictionary snapshots. The report is generated from that file. The simulator uses five worker processes and no external models.

## World and contact

Each of 20 seeds creates three isolated groups of four agents. Each group has 1,800 private exchanges. A random sender names a target. The listener guesses and subsequently receives the correct meaning. We use the distinct learner from Experiment 004 with the last 64 examples, two attributes with four possible values each, and two symbols from a four-symbol alphabet. Each agent assigns all 16 meanings unique words. Both slots may depend on both attributes. The learner assumes this structure and shares the target space with its peers.

Twelve off-diagonal meanings can be sampled uniformly. The other four are probe-only. We keep every seed even if group members disagree at contact. Each condition starts with a deep copy of the same population and sees the same 6,000 ordered interactions across 12 agents, including within-group interactions. The conditions are paired comparisons. A single seed provides one independent world.

## Interventions

| Condition | Who learns after each guess | Side information |
|---|---|---|
| frozen | Nobody | None |
| mix | The listener updates one personal dictionary for speaking and listening | Correct target |
| listen | The listener learns an incoming dictionary per foreign community, keeping its native code frozen | Source group and correct target |
| relay | Six shared directional translators separately learn how to convert source words to destination words | Known group pair and two utterances naming the same target |
| unpaired | Same translator architecture, but the destination example names an independently drawn target | Known group pair without reliable alignment |

Before the first observation for a new route, the system passes the original word through. Each listening dictionary stores 32 examples. Each translator keeps 64 paired examples and uses the source word as the input to the same two-attribute learner. The translator receives no semantic label. The environment arranges the aligned demonstration after the guess. The relay has access to more traffic per route than a single listener. Noisy or missing group IDs are outside this benchmark.

Convergence in mix is learned without a central dictionary or interpreter. The other two mechanisms are explicitly supplied. The simulation does not show agents spontaneously inventing translators or choosing to become multilingual. In listen they speak one code and can learn to read two others. No free-form language, language models or API token measurements are involved.

## Observer and costs

Probes read current policies without teaching them. The observer counts exact dictionary equality, fraction of native entries unchanged, and correct decoding on each target. Complete convergence requires identical dictionaries across all 12 agents. An original dictionary means any individual's dictionary at contact. Cross-group probes weight all targets equally. Traffic totals instead measure guesses made during training, before feedback, excluding local exchanges. These answer different questions.

Each symbol costs two bits. We charge four bits per utterance, four per feedback label, and four for the translated transmission where applicable. We also charge relays for the paired destination example. These are modeled payloads. No cost is charged for routes, compute, building the initial populations, or storage. Group IDs are assumed known. Corrective labels could themselves serve as explicit messages if available before the guess. A pre-agreed four-bit mapping would solve this closed task without training. Interpret the comparison as adaptation cost among initially incompatible groups.
