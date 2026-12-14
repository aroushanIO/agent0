# Research plan for reusable agent workflows

## Research question

How do deterministic execution, plan reuse, and compact wire encoding each affect correctness and cost when agents repeatedly apply the same instruction to different inputs?

The current evidence is exploratory. One provider model, a fixed catalog of numeric and string operations, and ten instruction families per run are insufficient to estimate general-purpose agent performance. The paper should report the boundary conditions and retain the negative direct-model result.

## Experiment 039 design

Freeze the tasks, oracle outputs, prompts, grading and analysis before collection. Keep development tasks and held-out families separate. The proposed held-out benchmark is at least 30 instruction families with 20 inputs each and at least two model providers. Include arithmetic, text cleanup and structured records, then add unsupported commands, changed rules, null values and inputs that distinguish easily confused plans. Explicitly mark unsupported cases and score correct abstention. Budget the final number of calls before collection.

| Arm | Model role | Execution and encoding |
|---|---|---|
| A. Direct English | Solve each input | Model emits the answer using the same final output contract |
| B. Plan per input | Produce a named plan for each input | Host validates and executes the named plan |
| C. Reusable named plan | Produce one named plan per instruction family | Same host and same operations as B. Reuse the validated plan |
| D. Reusable A0 | Reuse the exact plan produced for C | Encode as A0 and decode before the same execution code |
| E. Rule-only control | No model calls for known task families | Human-authored or preconfigured plan through the same execution code |

A versus B measures delegated execution with one model call per input. B versus C measures plan reuse. C versus D isolates encoding with paired identical plans and a parity check on outputs. E is the baseline when no interpretation is required. The result from directly prompting a model with A0 remains a separate diagnostic. Use fixed retry rules across applicable arms, randomize arm order, and record any incomplete calls as failures. State which arithmetic operations are equivalent and validate plans on held-out inputs even when their syntax differs from the reference.

## Measures and analysis

- Exact result accuracy, valid response rate, supported-task coverage, and correct abstention on unsupported inputs.
- Provider-reported input, output and cached tokens where available. Include setup and retries. Separately report transport bytes, including the handshake and error traffic.
- End-to-end latency with cold and warm runs. Report median and p95. Include model time, compilation, transfer and execution. Keep rate-limit events visible.
- Cost per correct result and the reuse break-even curve for 1, 2, 5, 10 and 20 inputs per instruction. Report raw token totals separately from cost estimates and identify the price schedule if converting to money.
- Report matched differences and 95% intervals by resampling whole task families, since inputs sharing a plan are correlated. Report by model and workload, then identify failures by planning, protocol validation or execution.
- For changed instructions, measure when the system correctly invalidates a plan and what errors occur when an old plan is reused. Keep plan version and capability profile in the trace.

## Positioning and release

External execution and model-generated plans have prior art. [Program of Thoughts](https://arxiv.org/abs/2211.12588) delegates calculation to a program executor. [LLMCompiler](https://proceedings.mlr.press/v235/kim24y.html) uses a planner and executor for function calls. Position this study around independently measuring **reuse, transport encoding and failure behavior** in repeated agent workflows.

1. Freeze the release candidate with sample generation seeds, model IDs, prompts, schemas, scorer and commands.
2. Keep raw synthetic inputs and sanitized responses, normalize usage and latency without removing failures, and add checks that reproduce every table.
3. Ask a second person to rerun the fixtures and review the measurement boundaries. Record deviations from the protocol.
4. Draft a preprint with method, baseline comparisons, limitations and reproduction instructions. Review redistribution terms and agree on authorship, license and release venue before making the repository or artifact public.
