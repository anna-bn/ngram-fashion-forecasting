"""Shared settings for the fashion trend forecasting project.

All file paths and fixed values used across the pipeline are defined here
once, so that each stage reads the same value instead of repeating it.
"""

import os

# Repo layout
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_THIS_DIR, "..", ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Reproducibility
RANDOM_SEED = 42

# Keyword generation
RAW_KEYWORDS_PATH = os.path.join(DATA_DIR, "keywords_raw_1900_2019.csv")
ANNOTATION_SHEET_PATH = os.path.join(DATA_DIR, "annotation_sheet_template.csv")
KEYWORD_MODEL_NAME = "qwen/qwen3.8-27b"
START_YEAR = 1900
END_YEAR_EXCLUSIVE = 2020
DECADE_STEP = 10
SLEEP_BETWEEN_CALLS_SECONDS = 2
SAMPLE_SIZE_PER_DECADE = 6

# Ngram scraping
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

# Feature engineering
FEATURES_PATH = os.path.join(DATA_DIR, "master_features.csv")

# Windows used for rolling means/stds/slopes/position features
FEATURE_WINDOWS = [5, 10, 15, 20]
# Autoregressive lag spacing
FEATURE_LAGS = [1, 2, 3, 5, 10, 20]
# Forecast horizon in years (target is defined at t + HORIZON)
FORECAST_HORIZON = 5
# Hypothesised fashion cycle length from Zajdela et al.
CYCLE_LENGTH = 20
# Trailing window used to measure whether CYCLE_LENGTH periodicity is present
CYCLE_AUTOCORR_WINDOW = 40
# Rows below this are dropped because they are numerically unstable. See methods.
NOISE_FLOOR = 1e-10

# Numerical guard for ratio denominators that may be zero. See methods.
EPS = 1e-15

# Modelling window. Earlier years remain available as feature history (a 1950
# row's 20-year lag reads 1930); they are excluded only as labelled examples.
# Pre-war corpus coverage is too sparse for this vocabulary to support
# five-year relative-change targets: before 1950, terms flicker near the
# detection floor and produce log ratios of 8+ that reflect corpus sparsity
# rather than cultural change.
MODEL_START_YEAR = 1950
# Minimum labelled rows a keyword must contribute to enter the sample.
MIN_ROWS_PER_KEYWORD = 40