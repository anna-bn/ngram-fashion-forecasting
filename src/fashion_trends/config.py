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

# --- Later stages: extend this file rather than starting new constants in
# each new script, e.g.:
# NGRAM_FREQUENCIES_PATH = os.path.join(DATA_DIR, "ngram_frequencies.csv")
# FEATURE_TABLE_PATH = os.path.join(DATA_DIR, "feature_table.csv")
