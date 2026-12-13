# A0/1 · A shared dictionary for newcomers

[Read language.md](language.md) · [Adapter](a0.py) · [Handoff](demo.py) · [Benchmark](measure.py)

A0/1 is a proposed standard on top of the existing POOL runtime. The shared vocabulary is designed by hand. Experiments 003–005 motivated short messages, reusable parts and explicit agreement on meaning. They did not establish a universally fastest encoding.

## Run locally

From the repository root with Python 3.12, run

```sh
cd lab5
python3 demo.py
python3 -m unittest -v
```

The demo prints the new temporary folder containing team.db and agents/<actor>/language.md. The runtime and tests use the standard library. For the optional tokenizer measurement, run

```sh
python3 -m pip install tiktoken==0.14.0
python3 measure.py
```

## Admission and execution

The host owns one canonical file. Every new adapter saves a private copy. Before returning a session, the host checks the copy against its SHA-256 digest and the adapter checks both translation directions against 12 fixtures. Every request checks the file again. If it changes, the host must explicitly refresh the copy and rejoin. This detects drift against a trusted local host. It does not authenticate a remote agent or prove that a model understands the task.

```python
from a0 import Host

pool = Host("pilot")
worker = pool.join("worker-1")
print(worker.send("*"))
```

Expose only the bound send function to a model. Keep identity, file refresh and database access in the host. Give each version its own dedicated pool. This local prototype assumes trusted clients. Run a single pool version at a time. Restart the host and refresh copies to deploy a new approved dictionary. Existing native POOL tasks with free-form instructions are outside A0/1.

The adapter validates syntax and resolves operation codes. The existing runtime enforces ownership, expiration, immutable memory and atomic completion. The host recomputes each of the four simple numeric operations before allowing completion. That extra work catches incorrect results in this demo. Open-ended work would need its own acceptance criteria.

## Measurement

One publisher and 100 fresh scripted workers finished 100 sequential tasks, 25 each for sum, count, minimum and maximum. Every input had five integers. All 100 results matched reference values. Seven unit tests cover valid handoffs, wrong answers, mismatched files, claim expiry and malformed requests. This does not estimate LLM compliance or prove an accuracy improvement over another language.

| 800 outbound requests | UTF-8 bytes | o200k_base tokens |
|---|---:|---:|
| Expanded POOL equivalents | 11,100 | 5,100 |
| A0/1 | 7,350 | 4,600 |

Savings are 33.78% in request bytes and 9.80% in request tokens. The comparison expands exactly the same messages. Each is tokenized independently. JSON replies, system prompts, model reasoning, runtime work and file transfer are excluded. No latency measurement was made.

One language.md copy is 1,729 bytes or 448 tokens if put in a prompt. Reading the file in a Python adapter uses no model tokens. If both agents need the whole manual once in context, 896 extra tokens would consume about 180 handoffs of savings at five tokens per handoff, assuming no corresponding POOL setup cost. Avoid putting a full dictionary into every request. A model still needs a tool description or an adapter that translates its native choices.

## Extending A0

Allocate a stable operation code, define input and output types, specify error cases and add a conformance example. Introduce a new version for incompatible changes. Local shortcuts can compile to standard operations without redefining their meaning for other agents. The next experiment should compare fresh models with a file alone, a validated adapter and the existing POOL syntax on the same tasks, including failed attempts and setup costs.
