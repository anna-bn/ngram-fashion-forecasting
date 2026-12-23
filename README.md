# Forecasting Fashion Macro-Trend Trajectories

This project investigates whether word frequency signals from the Google Books 
corpus can forecast the relative cultural prominence of women's fashion terms at a 
five-year horizon. Ridge regression and XGBoost are evaluated against naive 
persistence and historical-mean baselines using walk-forward validation with a
five-year embargo, and three experiments address the research questions on the
input window, the choice of model and a 20-year cycle.

The full write-up is in the [technical report](docs/technical_report.md).

## Key results

- XGBoost beats the historical-mean baseline (MAE 0.272 vs 0.297), and is better in 5 of 6 folds.
- Longer input histories help XGBoost but not Ridge.
- There is little evidence of a 20-year cycle.

## Pipeline

![Pipeline flowchart](docs/technical_report/pipeline_flowchart.png)

## Data

The data come from the [Google Books Ngram corpus](https://books.google.com/ngrams) (Michel et al., 2011), and the scraped frequencies are committed to this repository (see [`data/README.md`](data/README.md)).

## Setup

Python 3.11 or newer is required (see [`pyproject.toml`](pyproject.toml)).

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
make install
```

The keyword list and scraped frequencies are committed, so `make all` runs
without an application programming interface (API) key. Regenerating the keyword
list with `make keywords` requires a Groq API key. Create one at
<https://console.groq.com/keys> and set it in your shell:

```bash
export GROQ_API_KEY="your-key-here"
```

Regenerating the keyword list does not reproduce the validated list used in this
study, so keep the committed file.

## How to run

```bash
make all          # stages C to H, from the committed data through to results
make experiments  # stage I: RQ1 to RQ3 analyses (about six minutes; run after make all)
```

Stage letters follow the pipeline figure above.

The stages can also be run individually:

```bash
make keywords    # stage A: generate fashion keywords with a large language model
make scrape      # stage B: scrape Google Books Ngram frequencies
make features    # stages C and D: build the modelling table
make split       # stage E: define the walk-forward folds
make train       # stages F and G: fit the drift correction, Ridge and XGBoost on each fold
make predict     # stage G: predict on each fold's test rows
make results     # stage H: results table and error plot
make rq1         # stage I: input window length (RQ1)
make rq2         # stage I: Ridge against XGBoost (RQ2)
make rq3         # stage I: 20-year cycle (RQ3)
```

Keyword generation, scraping and feature engineering skip work whose output
already exists, so re-running is safe. `make features` prints the rows removed at
each filtering step and writes a table of 18,158 rows across 183 keywords.
`make results` reports per-fold error against the baseline and writes the results
table, per-keyword error and an error plot to `results/`, and `make experiments`
writes its tables and figures to `results/experiments/`. To force a rebuild,
delete the target file first, and run `make help` for all targets.

The annotation agreement (stage A.1) is not part of `make`. It is computed with
`Rscript scripts/annotation_agreement.R` from the completed annotation sheets,
which are not committed.

### Development

```bash
make test         # run the test suite
make clean-cache  # remove __pycache__ and .pytest_cache
```

## Tests

`make test` runs 21 tests in `tests/test_pipeline.py`, which check that:
- rolling slopes recover known slopes and stay undefined until the window fills
- the target is the correct log ratio, and is undefined rather than infinite when
  a term is absent at either end of the horizon
- features are unaffected by values after year *t*, so no future information
  enters them
- filtering removes undefined targets and keywords with too little history
- walk-forward splits keep every training target out of the test window, and the
  inner tuning split stays inside the training rows with the same embargo
- the drift correction is estimated from training rows only
- the declared feature registry matches the engineered features
- the cycle signature check finds simulated 20-year cycles, including one that
  ends in 1980, and rarely fires on series without one

## Repository structure

```
data/                   input data and documentation (see data/README.md)
docs/                   technical report, methodology overview, literature review,
                        ethics report and annotation material
notebooks/              exploratory data analysis
results/                model outputs (not tracked; rebuilt by make all)
scripts/                command-line runners for each stage, and the annotation
                        agreement script
src/fashion_trends/     the pipeline package
├── config.py           shared settings and thresholds
├── keyword_generation.py
├── ngram_scraping.py
├── feature_engineering.py
├── features.py         feature groups and lookback windows
├── drift.py            fold-aware correction for shared movement
├── modelling.py        walk-forward evaluation, Ridge and XGBoost
└── experiments.py      RQ1 to RQ3 analyses
tests/                  test suite
```

Start here: [`docs/technical_report.md`](docs/technical_report.md) for the
write-up, [`src/fashion_trends/`](src/fashion_trends/) for the pipeline,
[`notebooks/EDA.ipynb`](notebooks/EDA.ipynb) for the exploratory data analysis,
[`data/README.md`](data/README.md) for the dataset documentation.

## Reproducibility

- Shared settings (paths, years, horizon, cutoffs and thresholds) live in `config.py`, so adjusting a parameter requires editing only one line.
- The pipeline logic lives in importable modules under `src/fashion_trends/`, while `scripts/` holds thin runners that call them, so a function can be reused and tested on its own.
- `modelling.py` does not run unless the features declared in `features.py` match those present in the generated table.
- Randomness is fixed where possible: the stratified annotation sample and the simulated series in the RQ3 check use set seeds.

The API key is read from the environment rather than written into the code.

## Limitations and future work

Neither model predicts the direction of change better than the majority rate, so
a tool that tells a user whether a term will rise or fall would not yet be
reliable. Future work could calibrate the frequency signal against resale prices,
encode disappearing terms instead of excluding them, and train a classifier on
rise versus fall.

## Use of AI

Generative AI was used throughout this project, mainly to implement the pipeline code and to draft and edit parts of the documentation. The research design, methodological decisions and interpretation of the results are my own. I reviewed the code the results depend on most closely, such as the feature engineering, the target and the validation setup, and checked AI output against documentation and my data where I was unsure.

## Acknowledgements

I would like to thank Tilburg University for the opportunity and resources to carry out this project. I am especially grateful to my supervisor, Dr. Javad Pourmostafa, for his guidance and continuous support throughout the project, as well as my second reader, Dr. Federico Zamberlan, for his detailed feedback. I would also like to thank Dr. Willem van der Deijl-Kloeg for his valuable insights on the ethical aspects of the project. Finally, I would like to thank the three annotators who contributed their expertise to the validation of the keyword list: Jimin Lee, an independent fashion designer; Tanya Naumova, a fashion merchandising graduate; and Ana Lomidze, a fashion design graduate.

## License

MIT. See the [LICENSE](LICENSE) file.
