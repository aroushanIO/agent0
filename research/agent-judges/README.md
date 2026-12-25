# Agent Judges · Run 12

How often did a judge choose the expected escrow outcome in a simulated freelance marketplace? This replay checks the saved decisions from Run 12 of [The Judge Protects the Money, the Ban Protects the People](https://doi.org/10.5281/zenodo.25110781) by Abhishek Roushan.

From the repository root, run `python3 research/agent-judges/verify.py`. Python’s standard library is sufficient. The script exits with an error on duplicate cases per judge, inconsistent labels, unexpected coverage or differences from the archived figures.

## What the comparison means

On the same 300 simulated cases, the market judge and Claude each matched 300 expected decisions. OpenAI matched 290, Qwen 285, Gemini Small 274 and DeepSeek 247. Mistral covered only 43 of those cases and matched 41. Compare the common 300 separately from the full market and partial subset. These are outcomes from one simulation with recorded judge labels. They cannot establish accuracy on real disputes or reproduce the paper’s other runs.

## Data and method

- [decisions.csv](decisions.csv) has 2,294 unique judge–case pairs. The case number is an ordinal within this export. Expected outcomes come from the simulator. Checks count recorded steps. No messages, identities, free-text explanations or payment details are included.
- The source archive contains 751 market decisions and 1,568 panel records. For repeated panel evaluations we used the last record in file order for each judge and case. This drops 9 repeats for Qwen and 16 for Mistral. The remaining 1,543 panel decisions cover 300 distinct cases.
- [reference.csv](reference.csv) contains the sample count, accuracy and mean checks from the original metrics file. The common market row reuses 300 of the 751 market decisions. The checker recomputes each measure without contacting a model. It does not retrain agents or rerun the simulation.
