# Forecasting Fashion Macro-Trend Trajectories

Welcome to my repository. I'm Anna, and this is my capstone project for the MSc Data Science & Society programme at Tilburg University.

The project investigates whether word frequency signals from the Google Books corpus can forecast the relative cultural prominence of women's fashion terms at a five-year horizon. Ridge regression and XGBoost are evaluated against naive persistence and historical-mean baselines using walk-forward cross-validation.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
make install
```

Keyword generation requires a Groq API key. Create one at
<https://console.groq.com/keys> and set it in your shell:

```bash
export GROQ_API_KEY="your-key-here"
```

## Running the pipeline

```bash
make keywords    # stage 1 — generate fashion keywords with an LLM
make scrape      # stage 2 — scrape Google Books Ngram frequencies
make features    # stage 3 — build the modelling table
```

Each stage skips work whose output already exists, so re-running is safe. To
force a rebuild, delete the target file first.

Run `make help` for all available targets.

## Repository structure

```
data/                   generated data (see data/README.md)
deployment/             Streamlit app (placeholder)
docs/                   annotation guidelines
keys/                   public SSH key
notebooks/              exploratory data analysis
reports/                weekly activity reports
results/                model outputs
rmd/                    reproducibility and model deployment coursework
scripts/                CLI runners for each stage
src/fashion_trends/     the pipeline package
├── config.py           settings and thresholds
├── keyword_generation.py
├── ngram_scraping.py
├── feature_engineering.py
├── features.py         feature groups and lookback windows
└── drift.py            fold-aware corpus drift correction
tests/                  test suite
```

## Development

```bash
make test         # run the test suite
make clean-cache  # remove __pycache__ and .pytest_cache
```