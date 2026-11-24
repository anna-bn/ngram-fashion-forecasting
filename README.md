# Forecasting Fashion Macro-Trend Trajectories

Welcome to my repository. I'm Anna, and this is my capstone project for the MSc 
Data Science & Society programme at Tilburg University.

The project investigates whether word frequency signals from the Google Books 
corpus can forecast the relative cultural prominence of women's fashion terms at a 
five-year horizon. Ridge regression and XGBoost are evaluated against naive 
persistence and historical-mean baselines using walk-forward validation with a
five-year embargo, and three experiments address the research questions on the
input window, the choice of model and a 20-year cycle. The full write-up is in the
[technical report](docs/technical_report.md).

## Setup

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

Stage letters follow the pipeline figure in the technical report and the
methodology overview.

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

## Development

```bash
make test         # run the test suite
make clean-cache  # remove __pycache__ and .pytest_cache
```

## Tests

`make test` runs the 21 tests in [`tests/test_pipeline.py`](tests/test_pipeline.py),
which check the properties the methodology depends on:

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
keys/                   public SSH key
notebooks/              exploratory data analysis
overleaf-docker/        local Overleaf setup
reports/                weekly activity reports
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

The most important file for reproducibility is `config.py`, which holds the
shared paths, years, horizon, cutoffs and thresholds. Settings that belong to a
single stage are named constants at the top of their module, such as the model
grids in `modelling.py` and the RQ3 settings in `experiments.py`. Either way,
adjusting a parameter requires editing only one line instead of tracking down the
same value in several places and risking missing any.

Alongside this, the pipeline logic lives in importable modules under
`src/fashion_trends/`, while `scripts/` holds thin runners that call them. This
means a function can be reused and tested on its own, which is not possible when
the logic sits in notebook cells.

Furthermore, each stage reports what it did. `make features` prints the number of 
rows removed at every filtering step, which makes it possible to see where rows are 
lost and to notice when a change has an unintended effect. More strictly, 
`modelling.py` does not run unless the features declared in `features.py` match 
those present in the generated table.

Beyond the structure of the code, randomness is fixed where possible, so the
stratified annotation sample and the simulated series in the RQ3 check use set
seeds and produce the same result on every run.

Finally, the API key is read from the environment rather than written into the
code. An earlier version of this project had it hardcoded in a notebook, which is
one reason that notebook is no longer in the repository.

## Peer feedback

The peer review in week 4 identified several weaknesses in the repository, most of 
which have since been addressed.

The `README.md` was the main problem, since it had not been updated beyond the 
course exercises. This made it uninformative and was the main reason my peer could 
not review the repository fully. As a result my peer found no explanation of how to 
obtain a Groq API key, which blocked the first stage entirely. The root `README.md` 
has since been rewritten to address this while also explaining the project and the 
pipeline. A second `README.md` was added to `data/` to explain what the data is, 
and how it is organised.

Furthermore, running `python scripts/generate_keywords.py` directly gave a
`ModuleNotFoundError`, because the package had not been installed. The commands are
now wrapped in Make targets, so `make keywords` runs with the correct path and
`make install` is listed as part of setup.

My reviewer also noted that links in the weekly reports pointed to the project
homepage rather than to the file being referenced. These have been corrected.

Two suggestions were not adopted. The first was a standard Args and Returns 
docstring format throughout. I have used this where it adds something, as in 
`DriftCorrector`, but most functions here take a DataFrame and a window length, 
and documenting those in full would add length without adding information. The 
second was a dated table logging each AI interaction. I have instead written them 
as bulletpoints to keep consistency and allow for an easy way to skim through 
everything. 

## Further exploration

Each week I took one topic further than the workbook required. Full notes are in
the weekly reports.

**A duplication bug that inflated accuracy to 1.000.** Running `make all` twice
downloaded each page again, putting the same titles in both the training and test
sets. Fixed with `drop_duplicates()` in the `Cleaner`.
[`rmd/pipeline.py`](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/rmd/pipeline.py)

**Parametrised tests.** Rewrote the tests with pytest's `parametrize`, which also
showed what was not being tested.
[`tests/test_cleaner.py`](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/22314eff0c57812e10c189f59ee1a1a7ae661510/tests/test_cleaner.py)

**Ruff configuration.** Moved linting rules into `pyproject.toml` so they are
shared rather than passed as flags.
[`pyproject.toml`](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/f5cf1f7a60a3a3286dd0b5e9ca66eeeeabbebbbd/pyproject.toml)

**Branching and merge requests.** Worked through the buddy feature branch exercise
to practise the review workflow.
[`README2.md`](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/5e50754aba414881bec62a4f4211542cca1f34c7/README2.md)

**Extending the Streamlit app.** Added clickable sample titles and a batch
prediction table.
[`deployment/app.py`](https://gitlab.uvt.nl/rmd/2026-fall/u276920/-/blob/d9c6f73a2aea1621e483ec6e0e0a175c34a98e3c/deployment/app.py)

**Running Overleaf locally with Docker.** Installed and ran Overleaf locally,
which works as long as the Docker application is running.
[`reports/week04.md`](reports/week04.md)

## Future work

Neither model predicts the direction of change better than the majority rate, so
a tool that tells a user whether a term will rise or fall would not yet be
reliable. Future work could calibrate the frequency signal against resale prices,
encode disappearing terms instead of excluding them, and train a classifier on
rise versus fall. Only then would I build the Streamlit app I had planned, where a
user enters a fashion term and receives a five-year forecast.

## GenAI Literacy Synthesis

**Task patterns**: There is a clear pattern between what I hand over to generative AI (GenAI)
and what I do myself. Anything people read to navigate the project, such as docstrings and README
files, I write myself. This gives me control over how someone experiences the
repository, and it is work I have the skills to do. The technical implementation
is where I delegate, because I am not yet comfortable writing it unassisted. My
workflow is to describe the task, ask for a first draft, try to run it, and then
go through the file line by line. Where something does not make sense I ask for an
explanation, and where I am unsure of the reasoning I check the Python
documentation or other sources.

**Key limitations encountered**: The biggest mistake I found was actually one I noticed quite late. When deciding which features to engineer, I was short on time and approved a list without analysing it closely. A few days later, when I went through it properly, I realised the setup caused data leakage. I was surprised that this could happen, especially since the model was a newer one marketed as highly capable. I also found two other issues. A small constant added to avoid dividing by zero was affecting 590 observations, meaning their values were determined by the constant rather than the actual data. Another issue was that a log1p transformation, which was supposed to compress values across six orders of magnitude, did not really change anything because all my values were much smaller than 1. In all three cases, the code ran and the results looked reasonable at first.

I also noticed a recurring problem. The GenAI kept making assumptions about my setup instead of verifying. At one point, it even generated a Dockerfile without me asking, which would have overwritten my existing one if I had copied it without checking.

**Trade-off analysis**: The efficiency gain is real, especially for tasks that would have taught me relatively little. However, it also came at the cost of some learning. I had never used FastAPI or Streamlit before Week 6, but I implemented both without spending hours going through the documentation. This saved time, but I also missed the opportunity to learn them properly. The same applies to debugging: understanding why an error occurs is a valuable skill, but it is harder to develop when you immediately ask GenAI for a fix.

The bigger problem was less obvious. For several weeks, I worked with a pipeline I had not read line by line, and the three errors described above went unnoticed. It was only when I went through my feature engineering function by function that I fully understood what the code was doing and discovered the problems.

**Principles I would keep**: After discovering the data leakage, I stopped trusting GenAI output by default and started treating anything it generated as potentially flawed until I had checked it myself. The most important principle for me is to understand what each line of code does and why it is needed. If the reasoning behind a decision is based on a general principle rather than something specific to my data, I check whether it actually applies. I also avoid keeping code in my repository that I cannot explain, at least at a general level.

**Future intentions**: As I am already halfway through my capstone project and fairly happy with how things are going, I will continue working the same way while staying mindful of how I use GenAI. My advice to anyone starting this course is to connect the exercises and further explorations to their own projects and workflow, as this course provides meaningful tips, skills and tools.

## Acknowledgements

I would like to thank the three annotators who validated the keyword list: Ana
Lomidze, a fashion design graduate; Jimin Lee, an independent fashion designer;
and Tanya Naumova, a fashion merchandising graduate. None of them were involved
in generating the keyword list.
