# Limits of recursive self-improvement: data and code

This repository contains the data and the code behind the survey "On the Limits of Recursive Self-Improvement in Large Language Models" by Yushun Dong (Florida State University). With these files, readers can

- inspect every work that was found in the literature search, together with its classification,
- recompute all counts and all numbers that the survey derives itself,
- check the propositions numerically, and
- redraw all nine figures.

![The ladder of limits](figures/Fig1.png)

## Quick start

```bash
git clone https://github.com/yushundong/Limits-of-RSI.git
cd Limits-of-RSI
pip install -r requirements.txt   # only needed for the figures
bash run_all.sh
```

The script merges the search records, runs all checks, and redraws the figures. It takes about half a minute on a laptop and needs neither a GPU nor network access. Each check prints one line that starts with `ok` or `FAIL`, and the script stops with an error if a check fails.

Every program can also be run on its own:

| Command | What it does | Requirements |
|---|---|---|
| `python code/make_records.py` | Merges duplicates in `records_raw.csv`, marks the cited works, and writes `records.csv` and `corpus_counts.json` | Python 3.8 or later |
| `python code/check_numbers.py` | Recomputes the numbers derived in the survey and compares them with the printed values, section by section | Python 3.8 or later |
| `python code/check_propositions.py` | Checks the propositions, Eq. (4), and the examples of Appendix A numerically | Python 3.8 or later |
| `python code/make_figures.py` | Draws Figs. 1 to 9 as PDF and PNG | matplotlib, numpy |

The versions in `requirements.txt` were used with Python 3.12 to produce the supplied figures. The figures are set in Arial or Helvetica if one of these fonts is installed. With another font, line breaks in the figures can differ slightly.

## Contents

| Path | Content |
|---|---|
| `data/records_raw.csv` | The 1,191 records returned by the ten topic searches, before duplicates were merged |
| `data/records.csv` | The 949 distinct works with their classification |
| `data/corpus_counts.json` | Counts of the distinct records, used in the text, in Fig. 3, and in Table C2 |
| `data/reported_values.json` | Values from the cited works that are shown in the figures, each with its source |
| `data/references.bib` | The 347 cited works in BibTeX format |
| `code/` | The four programs described above |
| `figures/` | Figs. 1 to 9, as drawn by `code/make_figures.py` |

## Data dictionary

Both CSV files are encoded in UTF-8 and have one record per row.

| Column | Meaning |
|---|---|
| `title`, `authors`, `venue` | Bibliographic data. Long author lists are shortened |
| `year`, `month` | Date recorded in the search, which may precede the formal publication. An empty month or `0` means that the month is unknown |
| `arxiv` | arXiv number, if there is one |
| `url` | Address of the work |
| `topic` | Topic of the search. In `records.csv`, a work found in several topics lists all of them |
| `kind` | Main contribution of the work: `empirical`, `theorem`, `position`, `survey`, `system`, `model`, `report`, `benchmark`, or `book` |
| `limit` | Family of limits to which the results refer: `evaluation`, `compute`, `feedback`, `data`, `optimization`, `safety`, `architecture`, `social`, `computability`, `information`, `physical`, or `none` |
| `stance` | `limit` if the work supports a limit, `counter` if it contradicts one, and `neutral` otherwise |
| `read` | Part of the work that was examined: `full` text, `abstract`, or `snippet` (an excerpt) |
| `importance` | Relevance to the question of limits, from 1 (low) to 3 (high) |
| `key_in_survey` | Key in `references.bib` if the survey cites the work (only in `records.csv`) |

If the classification of a merged record differed between topics, then the record from the topic "Surveys and history" took precedence, followed by the one with the highest importance and the greatest reading depth. Two surveys and one manuscript were added after the merge. They are contained in `code/make_records.py`, so that the step from 1,191 to 949 records is fully reproducible.

## What is checked

| Statement | How it is checked |
|---|---|
| Proposition 1(b): no generation of a closed deterministic loop learns all sequences up to a certain complexity | The sequence from the proof is constructed for 40 toy generations |
| Proposition 2: the evidence of the verifier bounds the accuracy of accepted candidates | Numerical integration for concave and non-concave ROC curves, with thresholds and with the best of N candidates |
| Proposition 3: the solvable task size grows with the logarithm of the evidence | 20,000 random parameter settings |
| Proposition 4: growth below a software ceiling peaks at a completed share of 1 - 1/r0 | Grid search for the peak, integration of the time to reach it |
| Proposition 5: a fixed test set certifies only finitely many promotions | Largest number allowed by the sum of the required improvements, compared with the bound |
| Eq. (4): long-run error with a constant share of fresh data | Exact Markov chain, without using the recursion |
| Numbers in Sections 2 to 10 and in Table C2 | Recomputed from the formulas and the data, compared with the range that rounds to the printed value |

Numerical checks can reveal errors, but they do not replace the proofs, which are given in Appendix A of the survey.

## Scope of the data

- The search ended on December 23, 2026. Later works are not included.
- The records were collected and classified with the support of an AI tool.
- The collection covers mainly sources in English, and many works from 2026 are preprints whose results still await replication. The counts thus describe this collection and not the whole field.
- The titles, first authors, and numbers of all 632 records with an arXiv number were compared with the arXiv database.
- The values in `reported_values.json` were taken from the cited works. They were not measured again.

## License

- **Code** (`code/` and `run_all.sh`): [MIT License](LICENSE)
- **Data and figures** (`data/` and `figures/`): [Creative Commons Attribution 4.0 International](LICENSE-DATA.md)

The works listed in the data remain under the licenses of their authors and publishers.

## Citation

If you use these data or this code, please cite this repository. The button "Cite this repository" on GitHub provides the reference, which is stored in [`CITATION.cff`](CITATION.cff).

## Corrections

If you find an error in a record or in the code, please open an [issue](https://github.com/yushundong/Limits-of-RSI/issues) and name the title of the record or the line of the program.
