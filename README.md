# Forecasting Fashion Macro-Trend Trajectories

Welcome to my repository. I'm Anna, and this is my capstone project for the MSc 
Data Science & Society programme at Tilburg University.

The project investigates whether word frequency signals from the Google Books 
corpus can forecast the relative cultural prominence of women's fashion terms at a 
five-year horizon. Ridge regression and XGBoost are evaluated against naive 
persistence and historical-mean baselines using walk-forward cross-validation.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
make install
```

The keyword list and scraped frequencies are committed, so `make all` runs
without an API key. Regenerating the keyword list with `make keywords` requires a
Groq API key. Create one at <https://console.groq.com/keys> and set it in your
shell:

```bash
export GROQ_API_KEY="your-key-here"
```

## How to run

```bash
make all         # stages 3 to 7, from the committed data through to results
```

The stages can also be run individually:

```bash
make keywords    # stage 1: generate fashion keywords with an LLM
make scrape      # stage 2: scrape Google Books Ngram frequencies
make features    # stage 3: build the modelling table
make split       # stage 4: define the walk-forward folds
make train       # stage 5: fit the baseline model on each fold
make predict     # stage 6: predict on each fold's test rows
make results     # stage 7: results table and error plot
```

Keyword generation, scraping and feature engineering skip work whose output
already exists, so re-running is safe. `make features` prints the rows removed at
each filtering step and writes a table of 19,858 rows across 209 keywords.
`make results` reports per-fold error against the baseline and writes the results
table, per-keyword error and an error plot to `results/`. To force a rebuild,
delete the target file first, and run `make help` for all targets.

## Development

```bash
make test         # run the test suite
make clean-cache  # remove __pycache__ and .pytest_cache
```

## Tests

`make test` runs the suite in [`tests/test_pipeline.py`](tests/test_pipeline.py),
which checks the properties the methodology depends on:

- the target is the correct log ratio, and is undefined rather than infinite when
  a term is absent at either end of the horizon
- features are unaffected by values after year *t*, so no future information
  enters them
- walk-forward splits keep every training target out of the test window
- the drift correction is estimated from training rows only
- the declared feature registry matches the engineered features

## Repository structure

```
data/                   input data and documentation (see data/README.md)
docs/                   literature review, methodology overview, annotation material
keys/                   public SSH key
notebooks/              exploratory data analysis
reports/                weekly activity reports
results/                model outputs
scripts/                CLI runners for each stage
src/fashion_trends/     the pipeline package
├── config.py           settings and thresholds
├── keyword_generation.py
├── ngram_scraping.py
├── feature_engineering.py
├── features.py         feature groups and lookback windows
├── drift.py            fold-aware correction for shared movement
└── modelling.py        walk-forward evaluation
tests/                  test suite
```
Start here: [`src/fashion_trends/`](src/fashion_trends/) for the pipeline,
[`notebooks/EDA.ipynb`](notebooks/EDA.ipynb) for the EDA,
[`data/README.md`](data/README.md) for the dataset documentation.

## Reproducibility 

The most important file for reproducibility is `config.py`. Every threshold,
path and constant is set there, so adjusting a parameter requires editing only one
line instead of tracking down the same value in several places and risking
missing any.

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
stratified annotation sample uses a set seed and produces the same result on every
run.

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
and how it is organized.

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

**Running Overleaf locally with Docker.**

## Future work

Once I finish the tree model pipeline as well, I'd like to create a Streamlit app 
version that allows the user to input a fashion term and receive a prediction on 
whether it will rise or fall in popularity in the next 5 years. 

## GenAI Literacy Synthesis

**Task patterns**: There is a clear pattern between what I hand over to GenAI and what I
do myself. Anything people read to navigate the project, such as docstrings and README
files, I write myself. This gives me control over how someone experiences the
repository, and it is work I have the skills to do. The technical implementation
is where I delegate, because I am not yet comfortable writing it unassisted. My
workflow is to describe the task, ask for a first draft, try to run it, and then
go through the file line by line. Where something does not make sense I ask for an
explanation, and where I am unsure of the reasoning I check the Python
documentation or other sources.

**Key limitations encountered**: The biggest mistake I found was actually one I noticed quite late. When deciding which features to engineer, I was short on time and approved a list without analyzing it closely. A few days later, when I went through it properly, I realised the setup caused data leakage. I was surprised that this could happen, especially since the model was a newer one marketed as highly capable. I also found two other issues. A small constant added to avoid dividing by zero was affecting 590 observations, meaning their values were determined by the constant rather than the actual data. Another issue was that a log1p transformation, which was supposed to compress values across six orders of magnitude, did not really change anything because all my values were much smaller than 1. In all three cases, the code ran and the results looked reasonable at first.

I also noticed a recurring problem. The GenAI kept making assumptions about my setup instead of verifying. At one point, it even generated a Dockerfile without me asking, which would have overwritten my existing one if I had copied it without checking.

**Trade-off analysis**: The efficiency gain is real, especially for tasks that would have taught me relatively little. However, it also came at the cost of some learning. I had never used FastAPI or Streamlit before Week 6, but I implemented both without spending hours going through the documentation. This saved time, but I also missed the opportunity to learn them properly. The same applies to debugging: understanding why an error occurs is a valuable skill, but it is harder to develop when you immediately ask GenAI for a fix.

The bigger problem was less obvious. For several weeks, I worked with a pipeline I had not read line by line, and the three errors described above went unnoticed. It was only when I went through my feature engineering function by function that I fully understood what the code was doing and discovered the problems.

**Principles I would keep**: After discovering the data leakage, I stopped trusting GenAI output by default and started treating anything it generated as potentially flawed until I had checked it myself. The most important principle for me is to understand what each line of code does and why it is needed. If the reasoning behind a decision is based on a general principle rather than something specific to my data, I check whether it actually applies. I also avoid keeping code in my repository that I cannot explain, at least at a general level.

**Future intentions**: As I am already halfway through my capstone project and fairly happy with how things are going, I will continue working the same way while staying mindful of how I use GenAI. My advice to anyone starting this course is to connect the exercises and further explorations to their own projects and workflow, as this course provides meaningful tips, skills and tools.