"""Feature registry: conceptual groups and lookback windows.

Two things are declared here, both *a priori* -- by what a feature represents,
not by how it performed:

  GROUPS    conceptual blocks, for ablation studies (RQ3)
  LOOKBACK  how many years of history each feature reaches back, for the
            input-window comparison (RQ1)

Why groups rather than individual features: the engineered columns are almost
perfectly collinear (roll_mean_5 correlates 0.999 with sig_lag_2, and
ratio_prior_max_15 with ratio_prior_max_20 at 1.000). Attribution to a single
column is therefore arbitrary -- a tree model splits on whichever twin it saw
first, and SHAP divides credit between interchangeable variables essentially at
random. Reporting at group level is stable under that collinearity and maps
onto claims the thesis can actually make ("cyclicality features do not
contribute") instead of ones it cannot ("slope_15yr matters more than
slope_20yr").

Groups are fixed before any results are inspected. Selecting features by
observed performance would invalidate the walk-forward estimates, since the
choice would be informed by the test folds.

LOOKBACK notes: expanding-history features (drawdown, years_since_*, the
expanding z-scores) have unbounded reach and are marked math.inf, so a
"window <= 5" condition correctly excludes them rather than quietly granting
it sixty years of history.
"""

import math

# --- Conceptual groups -----------------------------------------------------
GROUPS: dict[str, list[str]] = {
    "level": [
        "sig_t",
        "sig_t_detrended",
        "sig_lag_1",
        "sig_lag_2",
        "sig_lag_3",
        "sig_lag_5",
        "sig_lag_10",
        "sig_lag_20",
        "roll_mean_5",
        "roll_mean_10",
        "roll_mean_15",
        "roll_mean_20",
    ],
    "momentum": [
        "slope_5yr",
        "slope_10yr",
        "slope_15yr",
        "slope_20yr",
        "slope_accel_5",
        "delta_1",
        "delta_5",
    ],
    "volatility": [
        "roll_std_5",
        "roll_std_10",
        "roll_std_15",
        "roll_std_20",
        "cv_10",
    ],
    "position": [
        "ratio_prior_max_5",
        "ratio_prior_max_10",
        "ratio_prior_max_15",
        "ratio_prior_max_20",
        "pct_rank_20",
        "drawdown_from_peak",
        "sig_z_expanding",
        "sig_vs_expanding_mean",
        "sig_z_10",
        "sig_z_20",
    ],
    "cyclicality": [
        "autocorr_lag20",
        "ratio_vs_lag20",
        "diff_vs_lag20",
        "years_since_peak",
        "years_since_trough",
    ],
    "lifecycle": [
        "years_since_first_appearance",
        "nonzero_frac_10",
        "zero_run_length",
        "insufficient_history",
    ],
    "context": [
        "rel_year",
        "corpus_mean_t",
    ],
}

# Never used as predictors: identifiers, the raw signal, and targets.
NON_FEATURES: set[str] = {
    "keyword",
    "year",
    "frequency",
    "target_log_5",
    "target_pct_5",
}

# --- Lookback horizon, in years -------------------------------------------
LOOKBACK: dict[str, float] = {
    # no history: current observation only
    "sig_t": 0,
    "sig_t_detrended": 0,
    "rel_year": 0,
    "corpus_mean_t": 0,
    "insufficient_history": 0,
    # explicit lags
    "sig_lag_1": 1,
    "sig_lag_2": 2,
    "sig_lag_3": 3,
    "sig_lag_5": 5,
    "sig_lag_10": 10,
    "sig_lag_20": 20,
    "delta_1": 1,
    "delta_5": 5,
    # rolling windows
    "roll_mean_5": 5,
    "roll_std_5": 5,
    "slope_5yr": 5,
    "ratio_prior_max_5": 5,
    "slope_accel_5": 10,  # 5-year slope differenced 5 years back
    "roll_mean_10": 10,
    "roll_std_10": 10,
    "slope_10yr": 10,
    "ratio_prior_max_10": 10,
    "cv_10": 10,
    "sig_z_10": 10,
    "nonzero_frac_10": 10,
    "roll_mean_15": 15,
    "roll_std_15": 15,
    "slope_15yr": 15,
    "ratio_prior_max_15": 15,
    "roll_mean_20": 20,
    "roll_std_20": 20,
    "slope_20yr": 20,
    "ratio_prior_max_20": 20,
    "pct_rank_20": 20,
    "sig_z_20": 20,
    "ratio_vs_lag20": 20,
    "diff_vs_lag20": 20,
    # unbounded: expanding or since-inception
    "autocorr_lag20": 40,  # 40-year rolling correlation at lag 20
    "drawdown_from_peak": math.inf,
    "sig_z_expanding": math.inf,
    "sig_vs_expanding_mean": math.inf,
    "years_since_peak": math.inf,
    "years_since_trough": math.inf,
    "years_since_first_appearance": math.inf,
    "zero_run_length": math.inf,
}


# --- Accessors -------------------------------------------------------------
def all_features() -> list[str]:
    """Every declared predictor, in group order."""
    return [c for cols in GROUPS.values() for c in cols]


def group_of(feature: str) -> str | None:
    """Which conceptual group a feature belongs to."""
    for name, cols in GROUPS.items():
        if feature in cols:
            return name
    return None


def features_for_window(max_window: float, columns: list[str] | None = None) -> list[str]:
    """Predictors whose lookback does not exceed `max_window` years.

    Used for the input-window comparison: a condition of `max_window=5` must
    exclude not only slope_15yr but also sig_lag_20, autocorr_lag20 and every
    expanding-history feature, or the condition silently has access to the
    keyword's entire past.
    """
    pool = columns if columns is not None else all_features()
    return [c for c in pool if LOOKBACK.get(c, math.inf) <= max_window]


def features_excluding_groups(exclude: list[str], columns: list[str] | None = None) -> list[str]:
    """Predictors with whole conceptual groups removed, for ablation runs."""
    unknown = set(exclude) - set(GROUPS)
    if unknown:
        raise KeyError(f"Unknown group(s): {sorted(unknown)}. Available: {sorted(GROUPS)}")
    dropped = {c for g in exclude for c in GROUPS[g]}
    pool = columns if columns is not None else all_features()
    return [c for c in pool if c not in dropped]


def check_registry(df_columns: list[str]) -> dict[str, list[str]]:
    """Verify the registry matches an actual feature table.

    Guards the two failure modes that silently corrupt RQ1 and RQ3: a column
    present in the data but absent from GROUPS (so it is never used, or worse,
    used but unattributed), and a declared feature missing a LOOKBACK entry
    (so it defaults to infinity and vanishes from every window condition).
    """
    declared = set(all_features())
    actual = set(df_columns) - NON_FEATURES
    report = {
        "in_data_not_in_groups": sorted(actual - declared),
        "in_groups_not_in_data": sorted(declared - actual),
        "missing_lookback": sorted(c for c in declared if c not in LOOKBACK),
    }
    for key, items in report.items():
        if items:
            print(f"WARNING [{key}]: {items}")
    if not any(report.values()):
        print(f"Registry OK: {len(declared)} features across {len(GROUPS)} groups.")
    return report
