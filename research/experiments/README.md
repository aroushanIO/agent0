# Experiment archive

Start with the [Colab notebooks](../../notebooks/) for an interactive run, or use the local workflow below to reproduce the everyday task comparison. These snapshots preserve the code, measurements and supporting files supplied with each run. See [reusable plans](../reusable-plans/) for the maintained scripts.

## Run locally

From the repository root with Python 3.10 or newer, run

```sh
python research/experiments/manage.py
python research/experiments/manage.py --unpack 036
cd research/experiments/work/036
python suite.py
```

The first command verifies the [SHA-256 manifest](SHA256SUMS). The second checks it again and extracts a clean working copy. If the directory exists, pass a fresh path with `--out`. The final command generates `tasks.jsonl` and `summary.csv` for 100 cases. Install `tiktoken==0.14.0` for the optional token columns. Its first use may download vocabulary data.

## Language studies

| Run | Question or topic |
| --- | --- |
| [research](archives/Agent0-research.zip) | Beyond A2A reproduction notes and benchmark |
| [011](archives/Agent0-011.zip) | Vocabulary emergence |
| [012](archives/Agent0-012.zip) | Communication across communities |
| [013-pilot](archives/Agent0-013-pilot.zip) | Detecting misunderstandings |
| [014](archives/Agent0-014.zip) | Code and field ambiguity |
| [015](archives/Agent0-015.zip) | Evolving dictionaries |
| [016](archives/Agent0-016.zip) | Meaning across private vocabularies |
| [017](archives/Agent0-017.zip) | Sarcasm in dialogue |
| [018](archives/Agent0-018.zip) | When short codes pay off |
| [019](archives/Agent0-019.zip) | Vocabulary retention |
| [020](archives/Agent0-020.zip) | Combining learned operations |
| [021](021/) | Learning conventions · unpacked source, tables, report and NumPy files |
| [022](022/) | Partner rotation · unpacked source, tables, report and NumPy files |

For 021 and 022, copy the directory to a scratch location and run `python verify.py` there with NumPy installed. These scripts check the saved experiments. The 022 verifier writes a summary. Keep the archived files unchanged.

## Protocols and workflows

| Run | Contents |
| --- | --- |
| [A0-v0.1](archives/Agent0-A0-v0.1.zip) | Experiments 023–027, Python and Node.js adapters |
| [A0-v0.2](archives/Agent0-A0-v0.2.zip) | Workflow protocol, model fixtures and verification |
| [034](archives/Agent0-034.zip) | Workflow benchmark and saved results |
| [034-Live](archives/Agent0-034-Live.zip) | Historical smoke test scripts and notes |
| [036](archives/Agent0-036.zip) | Everyday tasks and notes for 035–036 |
| [037](archives/Agent0-037.zip) | Hybrid planning and local execution |
| [038](archives/Agent0-038.zip) | Second live comparison and repeat script |

Use the exact linked label with `--unpack` for ZIP entries. For example, `--unpack 013-pilot` selects the pilot. Check the included documentation for dependencies and data requirements. Live scripts can call paid APIs.

## Adding a run

Keep one snapshot per version. Give new runs distinct names, add an entry here and update the manifest from the repository root. Keep editable notebooks in [notebooks](../../notebooks/) with cleared outputs and live mode off. Exclude credentials and private transcripts. Run the verifier before committing.
