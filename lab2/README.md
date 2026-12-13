# Experiment 003 · What does a learned code save?

[Results and seed audit](RESULTS.md) · [Learning simulation](experiment.py) · [Measurement script](report.py)

Four simulated agents start with different dictionaries. Can they agree on eight actions and shorten common ones under a budget? We give them a binary alphabet, a shared optimizer and a success signal. The agents learn conventions within those constraints. No language model participates in learning.

## Reproduce

From the repository root, using Python 3.12 and an environment with access to the tokenizer data on first use, run

```sh
cd lab2
python3 -m pip install tiktoken==0.14.0
python3 -m unittest -v
python3 report.py > RESULTS.md
```

## Design

Each agent starts with a random permutation between eight target IDs and eight marks. Targets have English names for benchmarking only. The sender encodes its target, the receiver inverts its private dictionary, and a correct guess earns 100 points. Every transmitted bit costs one point. Reads, writes and computations are held outside the score. This isolates communication cost.

1. **Agreement.** Use three bits per mark. Propose a random swap in one agent's dictionary and evaluate all 12 directed pairs on all eight targets equally. Simulated annealing accepts changes from the aggregate reward. Stop at complete agreement or after 600 proposals.
2. **Compression.** Freeze dictionaries. Optimize one shared prefix tree by swapping leaves or collapsing two siblings and splitting another leaf. Both ends receive each candidate codec together. Keep the best of the starting tree and 400 proposals using the target workload. A prefix tree lets agents decode a stream without separators. No Huffman lengths or frequency rankings initialize this search.
3. **Evaluation.** Test every ordered pair and action under exactly the training workload. The two workloads are uniform and a synthetic 45/20/12/8/6/4/3/2 percent split. Use the same 20 seeds in each. Reverse the latter split to test sensitivity. Tests independently parse concatenated bit streams across all agents.

The optimizer can test whole-team changes. This is centralized training with separate dictionaries at execution. It does not demonstrate spontaneous invention of a binary channel, grammar or decentralized negotiation. The eight actions are a closed set. Perfect decoding measures agreement on those actions, not accuracy on new tasks.

## Counting fairly

- English uses one short lowercase word per command. Wire cost counts UTF-8 payload bits. Each English word is distinguishable without a delimiter in this vocabulary. The readable English batch uses spaces.
- Fixed binary uses three bits. Huffman uses the known frequencies to compute a minimum expected length for a binary prefix code over single actions. A dictionary compressor can also apply that same encoding to English action IDs.
- The learned row uses bit lengths under ideal packing. If each command occupies a separate byte, all these binary codes fit in one byte for a single command. The fractional savings require packing across commands.
- For the tokenizer test we provide literal strings of zeros and ones, never raw bytes. Each single message is tokenized independently. For the batch test we concatenate 100 actions before tokenization. A deterministic decoder verifies the signals. A model's ability to reliably generate and parse those strings remains untested.
- Training traffic counts the payload of every scored trial, including rejected proposals, using its workload frequencies as exact repetitions. The simulator computes those repetitions by weighting. These are modeled bits, not measured network traffic. Break-even divides average extra training bits by mean savings per subsequent command. Baselines get prearranged dictionaries for free. Training computation, codebook distribution, prompts, API overhead and retries are excluded.

## Implication for Agent0

Keep the compact code inside a transport adapter when command sequences are predictable and can be batched. For interactive text tools, compare against one-word actions first. A change in command frequencies can erase the savings. A stronger next test would train online on an actual held-out Agent0 workload, charge for synchronization and measure successful task cost.
