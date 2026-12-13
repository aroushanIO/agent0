# Experiment 010 · Which memories should an agent read?

[Main results](RESULTS.md) · [Depth sweep](DEPTH.md) · [Read command](adapter.py) · [Omitted-link test](stress.py)

**For an exact case ID and a known schema, use an indexed lookup with only the required fields.** The direct SQL route and a dependency walk with fallback both returned 400 correct answers using 43.88 evidence tokens on average. The indexed lookup was simpler, had a lower median, and handled a hidden conflict that the dependency walk missed.

## Use the read command

From the repository root with Python 3.12, run the following. The first tokenizer load needs access to the encoding data.

```sh
cd lab9
python3 -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 tiktoken==0.14.0
export OPENBLAS_NUM_THREADS=1
python3 adapter.py "R C1013 allow" "R C1133 allow" "R C1577 allow"
python3 -m unittest -v
python3 benchmark.py
python3 depth.py
python3 stress.py
```

The three sample requests return a missing ledger, conflicting decisions and a supported value of 37. The read-only extension accepts `R <case> <operation>` and returns an answer, any issues and supporting record IDs. The operation can be bill, request, balance or allow. This experiment uses its own in-memory SQLite snapshot. It leaves the original POOL interpreter intact.

## Data and scoring

[corpus.py](corpus.py) regenerates 100 fictional tickets with 10 records each. They include invoices, payment ledgers, customer messages, prior agent decisions, orders and ticket links. Seventy tickets have intact current records. Ten lack a confirmed payment, ten contain conflicting current limits and ten point to a draft payment despite a current payment being present. Expired, draft and estimated values are distractors. IDs are synthetic.

Each case receives four questions. Retrieve the current billed amount, retrieve the requested refund, calculate the positive overpayment, or cap that overpayment at the approved limit. The decision rule is invented for the fixture. Expected answers come from generation variables. A separate deterministic reader uses only the retrieved evidence and a known operation. Missing or conflicting required values produce null. Thirty questions require null. A correct null can occur for the wrong reason when retrieval is incomplete. Evidence coverage is therefore reported separately.

- **full** returns every record. It is a deterministic upper bound with an exact case filter in the reader.
- **lsa5** retrieves five documents using cosine similarity on a 128-dimensional truncated SVD of TF-IDF features. The query combines the ID with natural-language question text. This is one local retrieval baseline. No generative model or neural embeddings are involved.
- **case5** uses the same ranking after restricting eligible records to the case.
- **sql** queries all current records of required types with a composite index. **sql-small** projects IDs, case, type, status and numeric value in Python. The read command uses this route.
- **links** follows only ticket pointers and rejects mismatched case, type or status. **checked** falls back to the indexed lookup for missing or visibly invalid pointers. Both return the same compact shape as sql-small.

Precision and recall pool relevant document counts across questions. Gold evidence includes every current record in each required category, including both sides of conflicts. An absent row has no gold document. Context sizes count only serialized evidence using o200k_base. Warm latency includes retrieval and serialization, excluding startup, tokenization, answer generation and networking. The full route serializes the snapshot anew each time. These timings are machine-specific and do not measure inference speed. The baseline question classifier is supplied to all readers. Structured routes also use it for retrieval.

## Where checking references failed

The extra stress test deletes the second approval pointer in each of the ten conflict tickets without deleting the underlying decisions. Every remaining pointer is valid. Both link routes then produce **10 wrong numeric answers out of 10**. The indexed lookup detects both decisions and abstains on all ten. A valid list of sources is not proof of completeness.

For this fixture, top-five retrieval used about 4.9 times the evidence tokens of compact SQL and missed 27 answerable questions. Increasing case-filtered depth to nine recovered all 400 answers at 373.41 tokens per question. Results depend on this schema, seed and vocabulary. This experiment does not measure LLM hallucination rates or establish that structured queries outperform semantic search for ambiguous questions.

[sample.py](sample.py) prepares an eight-case panel locally for optional model evaluation. It does not contact external services. Its full-ticket route includes all ten records of the ticket rather than the entire 1,000-record snapshot.
