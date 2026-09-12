"""Stage 3: build the modelling table from raw ngram frequencies.

Produces one row per (keyword, year) with:
  Block A  level and autoregressive lags
  Block B  momentum (slopes, deltas, acceleration)
  Block C  volatility
  Block D  position within the keyword's own history
  Block E  cyclicality (the ~20-year fashion cycle)
  Block F  lifecycle and support
  Block G  corpus normalization
  Block H  within-keyword normalization
  target   5-year log ratio (plus pct variants for interpretation only)

Two conventions that matter downstream:

1. All features are computed on log1p(frequency), not raw frequency. Ngram
   frequencies span many orders of magnitude; on the raw scale a handful of
   common terms dominate every rolling statistic, and ratios off a near-zero
   base explode.

2. NaN means "not computable" (insufficient history), never "zero". XGBoost
   learns a default split direction for NaN natively, so these are left in
   place rather than filled. Ridge cannot take NaN, so the runner also emits
   an `insufficient_history` flag and you should impute inside a fitted
   Pipeline (train-fold only) rather than globally here.
"""

import os

import numpy as np
import pandas as pd

from . import config


# -------------------------------------------------------------------------
# Fast rolling OLS slope
# -------------------------------------------------------------------------
def get_rolling_slope(series: pd.Series, window: int) -> pd.Series:
    """Slope of an OLS line fitted to each trailing window.

    The x positions within a window are always 0..window-1, so the centered
    x deviations and the denominator are constant and hoisted out of the
    loop. Because sum(x - x_bar) == 0, the y term of the covariance numerator
    cancels, so y need not be centered either.
    """
    x = np.arange(window)
    x_dev = x - x.mean()
    denom = np.dot(x_dev, x_dev)
    return series.rolling(window=window).apply(
        lambda y: np.dot(x_dev, y) / denom, raw=True
    )


def _years_since_running_extreme(series: pd.Series, kind: str) -> pd.Series:
    """Years since the keyword's running max (or min) was last set.

    Uses an expanding argmax/argmin so the value at time t depends only on
    data up to t. A local-maximum detector would need future points to
    confirm a peak, which would leak.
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


# -------------------------------------------------------------------------
# Per-keyword feature engineering
# -------------------------------------------------------------------------
def engineer_keyword_features(group: pd.DataFrame) -> pd.DataFrame:
    """Build all feature blocks for a single keyword's timeseries."""
    df = group.sort_values("year").copy().reset_index(drop=True)
    eps = config.EPS
    horizon = config.FORECAST_HORIZON
    cycle = config.CYCLE_LENGTH

    # Base signal: log1p tames the order-of-magnitude spread.
    df["sig_t"] = np.log1p(df["frequency"])
    sig = df["sig_t"]

    df["rel_year"] = df["year"] - config.NGRAM_YEAR_START

    # --- Block A: autoregressive lags ------------------------------------
    for lag in config.FEATURE_LAGS:
        df[f"sig_lag_{lag}"] = sig.shift(lag)

    # --- Block B: momentum ------------------------------------------------
    for w in config.FEATURE_WINDOWS:
        df[f"slope_{w}yr"] = get_rolling_slope(sig, window=w)
    # Change in short-term slope over one full window length.
    df["slope_accel_5"] = df["slope_5yr"] - df["slope_5yr"].shift(5)
    df["delta_1"] = sig - sig.shift(1)
    df["delta_5"] = sig - sig.shift(5)

    # --- Block C: volatility ----------------------------------------------
    for w in config.FEATURE_WINDOWS:
        df[f"roll_mean_{w}"] = sig.rolling(w).mean()
        df[f"roll_std_{w}"] = sig.rolling(w).std()
    # Scale-free volatility: a noisy rare term and a noisy common term compare.
    df["cv_10"] = df["roll_std_10"] / (df["roll_mean_10"].abs() + eps)

    # --- Block D: position within own history -----------------------------
    for w in config.FEATURE_WINDOWS:
        prior_max = sig.shift(1).rolling(w).max()
        df[f"ratio_prior_max_{w}"] = sig / (prior_max + eps)
    # Percentile of the current value within its own trailing distribution.
    df["pct_rank_20"] = sig.rolling(cycle).apply(
        lambda y: (y[:-1] < y[-1]).mean(), raw=True
    )
    # How far below its all-time high the term currently sits: the
    # "dormant and possibly due for revival" signal.
    expanding_max = sig.expanding().max()
    df["drawdown_from_peak"] = sig / (expanding_max + eps)

    # --- Block E: cyclicality --------------------------------------------
    # Direct comparisons to one cycle ago. Ridge can only take linear
    # combinations of features, so without these it structurally cannot
    # express "compare now to 20 years ago" from the two levels alone.
    df["ratio_vs_lag20"] = sig / (sig.shift(cycle) + eps)
    df["diff_vs_lag20"] = sig - sig.shift(cycle)
    # Self-calibrating cycle position: does not hard-code 20 years.
    df["years_since_peak"] = _years_since_running_extreme(sig, "max")
    df["years_since_trough"] = _years_since_running_extreme(sig, "min")
    # Tests whether ~20-year periodicity is actually present for this keyword,
    # rather than assuming it. This is the feature that speaks most directly
    # to the cyclicality question in RQ3.
    df["autocorr_lag20"] = sig.rolling(config.CYCLE_AUTOCORR_WINDOW).corr(
        sig.shift(cycle)
    )

    # --- Block F: lifecycle and support -----------------------------------
    nonzero = df["frequency"] > 0
    if nonzero.any():
        first_year = df.loc[nonzero.idxmax(), "year"]
        years_since = (df["year"] - first_year).astype(float)
        # NaN before the term ever appears: "did not exist yet" and "first
        # year of existence" are different states and must not both read 0.
        df["years_since_first_appearance"] = years_since.where(years_since >= 0)
    else:
        df["years_since_first_appearance"] = np.nan
    df["nonzero_frac_10"] = nonzero.rolling(10).mean()
    # Length of the run of zeros ending at t (0 if the current year is nonzero).
    zero_groups = (~(~nonzero)).cumsum()
    df["zero_run_length"] = (~nonzero).groupby(zero_groups).cumsum()

    # --- Block H: within-keyword normalization ----------------------------
    # Pooled across keywords, trailing signal shape barely correlates with the
    # target (r ~ -0.02); computed *within* keyword it is an order of magnitude
    # stronger (r ~ -0.18), because each term sits at its own baseline level
    # and pooling cancels the relationship. These features express the signal
    # relative to the keyword's own history, so a model does not have to spend
    # capacity inferring a separate intercept per keyword.
    #
    # Expanding (not full-series) statistics: the value at t uses only data up
    # to t, so nothing leaks backwards from the future.
    expanding_mean = sig.expanding().mean()
    expanding_std = sig.expanding().std()
    df["sig_z_expanding"] = (sig - expanding_mean) / (expanding_std + eps)
    df["sig_vs_expanding_mean"] = sig - expanding_mean
    # Same idea at window scale: where does the current value sit within the
    # trailing window, in that window's own units?
    for w in [10, 20]:
        df[f"sig_z_{w}"] = (sig - df[f"roll_mean_{w}"]) / (df[f"roll_std_{w}"] + eps)

    # --- Target -----------------------------------------------------------
    # Log ratio is the training target: it is symmetric and finite where a
    # raw percentage change off a near-zero base is not.
    #
    # Where a keyword's frequency falls to exactly zero within the horizon the
    # ratio is undefined, so the target is left missing rather than filled with
    # a placeholder. Adding an epsilon would assign those rows a large negative
    # value whose magnitude is set by the epsilon rather than by the data.
    future = df["frequency"].shift(-horizon)
    ratio = future / df["frequency"]
    df[f"target_log_{horizon}"] = np.log(ratio.where(ratio > 0))
    # Kept for interpretation and reporting only — do not train on this.
    df[f"target_pct_{horizon}"] = np.where(
        df["frequency"] > 0,
        (future - df["frequency"]) / df["frequency"],
        np.nan,
    )

    return df


# -------------------------------------------------------------------------
# Panel-level steps
# -------------------------------------------------------------------------
def add_corpus_normalization(df: pd.DataFrame) -> pd.DataFrame:
    """Detrend against the cross-sectional mean of all keywords per year.

    Google Books' composition shifts over time (volume, genre mix, the
    scientific-literature skew documented by Pechenick et al., 2015), so a
    rising raw frequency may reflect the corpus growing rather than the term
    gaining cultural prominence. Because every keyword is measured on the
    same years, the other keywords act as a control series: subtracting the
    per-year mean turns each feature from "did this term rise" into "did this
    term rise relative to fashion vocabulary generally".

    This uses only contemporaneous data (year t across keywords), so it
    introduces no look-ahead leakage.
    """
    df = df.copy()
    corpus_mean = df.groupby("year")["sig_t"].transform("mean")
    df["corpus_mean_t"] = corpus_mean
    df["sig_t_detrended"] = df["sig_t"] - corpus_mean
    return df


def add_insufficient_history_flag(df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    """Flag rows where any window-derived feature was not computable.

    Lets a model distinguish "this window was structurally unavailable" from
    "this window was genuinely flat/zero" — the two look identical once NaNs
    are imputed for Ridge.
    """
    df = df.copy()
    df["insufficient_history"] = df[feature_cols].isna().any(axis=1).astype(int)
    return df


def build_feature_table(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Run per-keyword engineering across the whole panel, then panel-level steps."""
    chunks = [
        engineer_keyword_features(group)
        for _, group in df_raw.groupby("keyword", sort=True)
    ]
    df = pd.concat(chunks, ignore_index=True)
    df = add_corpus_normalization(df)

    window_cols = [
        c
        for c in df.columns
        if c.startswith(("sig_lag_", "roll_", "slope_", "ratio_", "autocorr_", "pct_rank_"))
    ]
    df = add_insufficient_history_flag(df, window_cols)
    return df


def filter_modelling_rows(
    df: pd.DataFrame,
    noise_floor: float = config.NOISE_FLOOR,
    horizon: int = config.FORECAST_HORIZON,
    model_start_year: int = config.MODEL_START_YEAR,
    min_rows_per_keyword: int = config.MIN_ROWS_PER_KEYWORD,
) -> pd.DataFrame:
    """Restrict to rows that can actually support supervised learning.

    Deliberately NOT a blanket dropna(): that would discard every row with any
    unavailable long window and defeat the point of keeping NaNs for XGBoost.

    Four requirements, applied in order:
      1. a defined target
      2. a base frequency above the detection noise floor
      3. an observation year inside the modelling window
      4. enough labelled rows from the keyword to be worth fitting

    Note that step 3 restricts which rows become *labelled examples*, not which
    years inform the features: a 1950 row's 20-year lag still reads 1930.
    """
    target_col = f"target_log_{horizon}"
    n_start = len(df)

    df = df[df[target_col].notna()].copy()
    n_after_target = len(df)

    df = df[df["frequency"] > noise_floor].copy()
    n_after_floor = len(df)

    df = df[df["year"] >= model_start_year].copy()
    n_after_year = len(df)

    support = df.groupby("keyword")["keyword"].transform("size")
    df = df[support >= min_rows_per_keyword].copy().reset_index(drop=True)
    n_after_support = len(df)

    print(f"Rows before filtering:            {n_start}")
    print(f"  dropped, undefined target:      {n_start - n_after_target}")
    print(f"  dropped, below noise floor:     {n_after_target - n_after_floor}")
    print(f"  dropped, before {model_start_year}:         {n_after_floor - n_after_year}")
    print(f"  dropped, sparse keywords:       {n_after_year - n_after_support}")
    print(f"Rows in modelling table:          {n_after_support}")
    print(f"Keywords in modelling table:      {df['keyword'].nunique()}")
    return df


# NOTE: corpus-relative targets are deliberately NOT built here. Subtracting a
# per-year cross-sectional mean over the full panel leaks test-period
# information into training targets, because the mean for year t is computed
# from every keyword's t -> t+HORIZON change. See fashion_trends.drift for the
# fold-aware, leakage-free replacement.


def run() -> None:
    """Orchestrate stage 3."""
    os.makedirs(config.DATA_DIR, exist_ok=True)

    if not os.path.exists(config.NGRAM_RAW_PATH):
        raise FileNotFoundError(
            f"Raw ngram file not found at '{config.NGRAM_RAW_PATH}'. "
            "Run the ngram scraping stage first."
        )

    if os.path.exists(config.FEATURES_PATH):
        print(
            f"Feature table already exists at '{config.FEATURES_PATH}' — "
            "delete it first if you want to rebuild."
        )
        return

    print(f"Loading '{config.NGRAM_RAW_PATH}'...")
    df_raw = pd.read_csv(config.NGRAM_RAW_PATH)
    print(f"Loaded {len(df_raw)} rows across {df_raw['keyword'].nunique()} keywords.")

    df_features = build_feature_table(df_raw)
    df_model = filter_modelling_rows(df_features)

    df_model.to_csv(config.FEATURES_PATH, index=False)
    print(f"\nSaved feature table to '{config.FEATURES_PATH}'")

    target_col = f"target_log_{config.FORECAST_HORIZON}"
    print(f"\n{target_col} distribution:")
    print(df_model[target_col].describe().round(4))
    print(
        "\nCorpus drift is NOT removed here: doing so requires the per-year "
        "cross-sectional mean, which embeds future information. Use "
        "fashion_trends.drift.DriftCorrector inside each walk-forward fold."
    )
