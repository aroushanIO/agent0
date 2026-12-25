# Agent0 notebooks

| Experiment 034 | Notebook | Run |
| --- | --- | --- |
| Repaired workflow · recommended | [Agent0-034-Colab-Fixed.ipynb](Agent0-034-Colab-Fixed.ipynb) | [Open in Colab](https://colab.research.google.com/github/aroushanIO/agent0/blob/main/notebooks/Agent0-034-Colab-Fixed.ipynb) |
| Original comparison · historical baseline | [Agent0-034-Colab.ipynb](Agent0-034-Colab.ipynb) | [Open in Colab](https://colab.research.google.com/github/aroushanIO/agent0/blob/main/notebooks/Agent0-034-Colab.ipynb) |

1. Open the repaired workflow and leave `LIVE = False`. The default two cases use local fixtures.
2. Run the cells in order. Compare the compact and named rows in `results.csv`. The last cell downloads the results ZIP in Colab.
3. Use the original notebook to inspect the earlier protocol. It defaults to one case and prints an archive path. Download that file from the Colab Files pane.

The repaired runner builds the protocol frames on the host. It tests message overhead under that design. The two versions use different runners and defaults, so their totals are not directly comparable.

Live mode sends data to external providers and may incur charges. Use Colab Secrets for `OPENAI_API_KEY` and `GEMINI_API_KEY` and select available model names before enabling it. Keep outputs, credentials and generated downloads out of commits.

[Experiment bundles and local checks](../research/experiments/) · [Agent0 overview](../README.md)
