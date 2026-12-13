# Grove · Can an ordinary action carry a message?

Four independent learners share a grove for two visits at a time. There is no message action, writable symbol or conversation history. Harvesting fruit changes what a later visitor can see. [Read the recorded experiment](RESULTS.md).

## The world

Each episode draws two different agents, one of four trees to start bare, and one of two springs to flow at dusk. All draws are uniform and independent. Each visitor takes one action from the same menu. It can rest, pick from A, B, C or D, or dig left or right.

| Visit | Observation | Consequence |
| --- | --- | --- |
| Dawn | Fruit present and which spring will flow | Picking earns fruit and leaves a bare tree. Digging early yields nothing and leaves no trace. |
| Dusk | Only which trees still have fruit | Digging at the flowing spring earns 1. Fruit can still be picked instead. |

A, B, C and D are worth 0.16, 0.12, 0.08 and 0.04 respectively. Picking a bare tree earns zero. No agent sees the other’s identity, action, reward or parameters before acting. The grove resets after dusk. Each agent keeps its own policy between episodes.

## What changed?

In seed 0, when A started bare, the dawn visitor usually took B for a left spring and C for a right spring. Taking C meant giving up 0.04 in fruit. In seed 4 the same two scenes had opposite meanings. The code contains no mapping from trees to springs.

The team earned more on average while collecting less fruit at dawn. To check the role of information, the observer independently resampled the dawn cue while retaining the initial trees and the writer’s policy. This preserved the distribution of visible scenes but broke the relationship to the true spring. The trained teams then found water about half the time.

## Reproduce

From the repository root with Python 3.12, run

```sh
cd lab1
python3 -m pip install numpy==2.3.5
python3 -m unittest -v
python3 grove.py > RESULTS.md
```

The simulator runs locally without API keys. Each condition uses seeds 0–4 and 4,000 updates of 128 episodes each. A random ordered pair plays each batch. Each learner has an independent tabular softmax policy initialized uniformly. A policy gradient update uses the batch mean reward as a baseline.

- **team** gives both agents total fruit and water reward at the end.
- **private** credits each agent only for its own harvest or water.
- **restore** gives team rewards but replenishes any fruit picked before dusk. This also changes available fruit, so the independent cue test provides a second control without replenishment.

The passive observer computes exact expectations across all 12 ordered pairs and eight starting cases at each checkpoint. A uniform agent finds water one time in seven because it can choose seven actions. An agent that knows to dig but has no location information can reach 50%. The observer never updates a policy.

## Interpretation

This is learned indirect signaling through a physical change. The designers supplied the asymmetric information, two visits, persistent fruit state and incentives. The agents learned how to exploit that opportunity. This does not establish intention, grammar, a general language or savings over a predefined one-bit signal. The two visits impose a time boundary, and a four-tree scene still carries information.

The final stress test inserts unrelated foragers between visits with no retraining. It averages over all possible disturbance masks. A follow-up could test whether learning under disruption produces more resilient conventions.

Three or four bare trees never appear at dusk during normal training. Those policy rows retain their uniform initialization, so the agents dig correctly only one time in seven in those scenes. This helps explain why disturbed performance can fall below the 50% baseline for always digging.
