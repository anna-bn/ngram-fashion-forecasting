"""Feature engineering: builds the complete database from raw ngram frequencies.

Produces one row per (keyword, year), with lag, rolling, slope, position,
cyclicality, lifecycle features and the five-year log-ratio target.
Feature groups are declared in features.py.

NaN means "not computable from available history", never zero. XGBoost handles
this natively; Ridge requires imputation, applied inside a fitted pipeline so
that it is fitted per fold.
"""

import logging
import os

import numpy as np
import pandas as pd

from . import config

logger = logging.getLogger(__name__)

# Rolling OLS slope

def get_rolling_slope(series: pd.Series, window: int) -> pd.Series:
    """Slope of an OLS line fitted to each rolling window.
    """
    x = np.arange(window)
    x_dev = x - x.mean()
    denom = np.dot(x_dev, x_dev)
    return series.rolling(window=window).apply(
        lambda y: np.dot(x_dev, y) / denom, raw=True
    )

def _years_since_running_extreme(series: pd.Series, kind: str) -> pd.Series:
    """Years since the keyword's running max (or min) was last set.
    """
    values = series.to_numpy()
    out = np.full(len(values), np.nan)
    best = -np.inf if kind == "max" else np.inf
    best_idx = 0
    for i, v in enumerate(values):
        if np.isnan(v):
            continue
        improved = v > best if kind == "max" else v < best
        if improved:
            best = v
            best_idx = i
        out[i] = i - best_idx
    return pd.Series(out, index=series.index)

# Per-keyword feature engineering

def engineer_keyword_features(group: pd.DataFrame) -> pd.DataFrame:
    """Builds all features for a single keyword's timeseries."""
    df = group.sort_values("year").copy().reset_index(drop=True)
    eps = config.EPS
    horizon = config.FORECAST_HORIZON
    cycle = config.CYCLE_LENGTH


    # Base signal
    df["sig_t"] = np.log1p(df["frequency"])
    sig = df["sig_t"]


    # Autoregressive lags
    for lag in config.FEATURE_LAGS:
        df[f"sig_lag_{lag}"] = sig.shift(lag)


    # Rate of change
    for w in config.FEATURE_WINDOWS:
        df[f"slope_{w}yr"] = get_rolling_slope(sig, window=w)
    # Second order: the rate of change of the five-year slope
    df["slope_accel_5"] = df["slope_5yr"] - df["slope_5yr"].shift(5)


    # Rolling level and variability
    for w in config.FEATURE_WINDOWS:
        df[f"roll_mean_{w}"] = sig.rolling(w).mean()
        df[f"roll_std_{w}"] = sig.rolling(w).std()
    df["cv_10"] = df["roll_std_10"] / (df["roll_mean_10"].abs() + eps)

    # Position within own history
    for w in config.FEATURE_WINDOWS:
        prior_max = sig.shift(1).rolling(w).max()
        df[f"ratio_prior_max_{w}"] = sig / prior_max.where(prior_max > 0) # turns 0 denominators into NaN
    # How sig_t ranks against the previous 20 years
    df["pct_rank_20"] = sig.rolling(cycle).apply(
        lambda y: (y[:-1] < y[-1]).mean(), raw=True
    )
    # How far below its all-time high the term currently sits
    expanding_max = sig.expanding().max()
    df["drawdown_from_peak"] = sig / expanding_max.where(expanding_max > 0)


    # Cyclicality
    lag20 = sig.shift(cycle)
    df["ratio_vs_lag20"] = sig / lag20.where(lag20 > 0)
    df["diff_vs_lag20"] = sig - lag20
    df["years_since_peak"] = _years_since_running_extreme(sig, "max")
    df["years_since_trough"] = _years_since_running_extreme(sig, "min")
    df["autocorr_lag20"] = sig.rolling(config.CYCLE_AUTOCORR_WINDOW).corr(
        sig.shift(cycle)
    )

    # lifecycle and support
    nonzero = df["frequency"] > 0
    if nonzero.any():
        first_year = df.loc[nonzero.idxmax(), "year"]
        years_since = (df["year"] - first_year).astype(float)
        # NaN before first appearance, so that "did not exist yet" and "first
        # year of existence" are not both recorded as 0
        df["years_since_first_appearance"] = years_since.where(years_since >= 0)
    else:
        df["years_since_first_appearance"] = np.nan
    df["nonzero_frac_10"] = nonzero.rolling(10).mean()

    # within-keyword normalization: expresses the current value relative to the
    # term's own history, so that terms at different baseline levels compare.
    expanding_mean = sig.expanding().mean()
    expanding_std = sig.expanding().std()
    # How many standard deviations above or below its own historical average
    df["sig_z_expanding"] = (sig - expanding_mean) / (expanding_std + eps)
    # The same comparison without dividing, so it keeps the original units
    df["sig_vs_expanding_mean"] = sig - expanding_mean
    # Same idea over a fixed window rather than the full history
    for w in [10, 20]:
        df[f"sig_z_{w}"] = (sig - df[f"roll_mean_{w}"]) / (df[f"roll_std_{w}"] + eps)

    # Target: log ratio of the frequency five years ahead to the frequency now.
    # The log makes it symmetric.
    future = df["frequency"].shift(-horizon)
    ratio = (future / df["frequency"]).replace([np.inf, -np.inf], np.nan)
    df[f"target_log_{horizon}"] = np.log(ratio.where(ratio > 0))
    # Kept for interpretation and reporting only. Do not train on this!
    df[f"target_pct_{horizon}"] = np.where(
        df["frequency"] > 0,
        (future - df["frequency"]) / df["frequency"],
        np.nan,
    )

    return df

# Operations across all keywords

def build_feature_table(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Run per-keyword engineering across the whole panel, then panel-level steps."""
    chunks = [
        engineer_keyword_features(group)
        for _, group in df_raw.groupby("keyword", sort=True)
    ]
    df = pd.concat(chunks, ignore_index=True)
    return df

def filter_modelling_rows(
    df: pd.DataFrame,
    noise_floor: float = config.NOISE_FLOOR,
    horizon: int = config.FORECAST_HORIZON,
    min_rows_per_keyword: int = config.MIN_ROWS_PER_KEYWORD,
) -> pd.DataFrame:
    """Keep only rows that can be used for training and evaluation.

    Three requirements, applied in order:
      1. a defined target
      2. frequency above the noise floor (currently 0, so no rows are removed)
      3. enough labelled rows from the keyword to span the walk-forward folds
    """
    target_col = f"target_log_{horizon}"
    n_start = len(df)

    df = df[df[target_col].notna()].copy()
    n_after_target = len(df)

    df = df[df["frequency"] > noise_floor].copy()
    n_after_floor = len(df)

    support = df.groupby("keyword")["keyword"].transform("size")
    df = df[support >= min_rows_per_keyword].copy().reset_index(drop=True)
    n_after_support = len(df)

    logger.info(f"Rows before filtering:            {n_start}")
    logger.info(f"  dropped, undefined target:      {n_start - n_after_target}")
    logger.info(f"  dropped, below noise floor:     {n_after_target - n_after_floor}")
    logger.info(f"  dropped, sparse keywords:       {n_after_floor - n_after_support}")
    logger.info(f"Rows in modelling table:          {n_after_support}")
    logger.info(f"Keywords in modelling table:      {df['keyword'].nunique()}")
    return df


def run() -> None:
    """Build features"""
    os.makedirs(config.DATA_DIR, exist_ok=True)

    if not os.path.exists(config.NGRAM_RAW_PATH):
        raise FileNotFoundError(
            f"Raw ngram file not found at '{config.NGRAM_RAW_PATH}'. "
            "Run the ngram scraping stage first."
        )

    if os.path.exists(config.FEATURES_PATH):
        logger.info(
            f"Feature table already exists at '{config.FEATURES_PATH}'. "
            "Delete it first if you want to rebuild."
        )
        return

    logger.info(f"Loading '{config.NGRAM_RAW_PATH}'")
    df_raw = pd.read_csv(config.NGRAM_RAW_PATH)
    n_blank = int(df_raw["keyword"].isna().sum())
    if n_blank:
        logger.warning(f"Dropping {n_blank} rows with a blank keyword.")
        df_raw = df_raw.dropna(subset=["keyword"])
    logger.info(f"Loaded {len(df_raw)} rows across {df_raw['keyword'].nunique()} keywords.")

    df_features = build_feature_table(df_raw)
    df_model = filter_modelling_rows(df_features)

    df_model.to_csv(config.FEATURES_PATH, index=False)
    logger.info(f"Saved feature table to '{config.FEATURES_PATH}'")

    target_col = f"target_log_{config.FORECAST_HORIZON}"
    logger.info(f"{target_col} distribution:\n{df_model[target_col].describe().round(4)}")
