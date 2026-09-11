"""Shared configuration for the fashion macro-trend forecasting project.

Centralizes filesystem paths and constants reused across pipeline stages
(keyword generation, ngram scraping, feature engineering, model training,
evaluation) so later scripts don't redefine the same magic strings/numbers.
"""

import os

# --- Repo layout -------------------------------------------------------------
# This file lives at src/fashion_trends/config.py; climb two levels to reach
# the repo root, so paths resolve correctly regardless of the caller's cwd
# (unlike a hardcoded "../data", which breaks depending on where you invoke
# the script from).
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_THIS_DIR, "..", ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# --- Reproducibility -----------------------------------------------------
RANDOM_SEED = 42

# --- Stage 1: keyword generation ------------------------------------------
RAW_KEYWORDS_PATH = os.path.join(DATA_DIR, "keywords_raw_1900_2019.csv")
ANNOTATION_SHEET_PATH = os.path.join(DATA_DIR, "annotation_sheet_template.csv")
KEYWORD_MODEL_NAME = "qwen/qwen3.8-27b"
START_YEAR = 1900
END_YEAR_EXCLUSIVE = 2020
DECADE_STEP = 10
SLEEP_BETWEEN_CALLS_SECONDS = 2
SAMPLE_SIZE_PER_DECADE = 6

# --- Stage 2: ngram scraping ----------------------------------------------
NGRAM_RAW_PATH = os.path.join(DATA_DIR, "raw_ngram_frequencies.csv")
NGRAM_FAILED_PATH = os.path.join(DATA_DIR, "ngram_failed_keywords.csv")

NGRAM_URL = "https://books.google.com/ngrams/json"
NGRAM_YEAR_START = 1900
NGRAM_YEAR_END = 2019
NGRAM_CORPUS = 26  # English 2019
NGRAM_SMOOTHING = 0
NGRAM_CASE_INSENSITIVE = True
NGRAM_SLEEP_SECONDS = 1.2
NGRAM_TIMEOUT_SECONDS = 10
NGRAM_MAX_RETRIES = 3
NGRAM_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# --- Stage 3: feature engineering -----------------------------------------
FEATURES_PATH = os.path.join(DATA_DIR, "master_features.csv")

# Windows used for rolling means/stds/slopes/position features.
FEATURE_WINDOWS = [5, 10, 15, 20]
# Autoregressive lag spacing (geometric-ish).
FEATURE_LAGS = [1, 2, 3, 5, 10, 20]
# Forecast horizon in years (target is defined at t + HORIZON).
FORECAST_HORIZON = 5
# Hypothesised fashion cycle length from Laver's Law / Zajdela et al.
CYCLE_LENGTH = 20
# Trailing window used to measure whether CYCLE_LENGTH periodicity is present.
CYCLE_AUTOCORR_WINDOW = 40
# Rows whose raw frequency at t is below this are dropped: a relative-change
# target computed off a near-zero base is numerically unstable and mostly noise.
NOISE_FLOOR = 1e-10

EPS = 1e-15
TARGET_EPS = 1e-12

# Modelling window. Earlier years remain available as feature history (a 1950
# row's 20-year lag reads 1930); they are excluded only as labelled examples.
# Pre-war corpus coverage is too sparse for this vocabulary to support
# five-year relative-change targets: before 1950, terms flicker near the
# detection floor and produce log ratios of 8+ that reflect corpus sparsity
# rather than cultural change.
MODEL_START_YEAR = 1950
# Minimum labelled rows a keyword must contribute to enter the sample.
MIN_ROWS_PER_KEYWORD = 40