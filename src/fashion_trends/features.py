"""Feature registry: conceptual groups and lookback windows.

GROUPS assigns each feature to a conceptual block, used for the ablation in RQ3.
LOOKBACK records how many years of history each feature reaches back, used for
the input-window comparison in RQ1.

Both are assigned by what each feature measures, decided before any results
were examined.

Some features look at the keyword's entire history rather than a fixed window.
These are marked math.inf, so that a window condition excludes them instead of
letting them through with access to the full series.
"""

import logging
import math

logger = logging.getLogger(__name__)

# Conceptual groups
GROUPS: dict[str, list[str]] = {
    "level": [
        "sig_t",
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
    "rate_of_change": [
        "slope_5yr",
        "slope_10yr",
        "slope_15yr",
        "slope_20yr",
        "slope_accel_5",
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

# Lookback horizon, in years
LOOKBACK: dict[str, float] = {
    # no history
    "sig_t": 0,
    # explicit lags
    "sig_lag_1": 1,
    "sig_lag_2": 2,
    "sig_lag_3": 3,
    "sig_lag_5": 5,
    "sig_lag_10": 10,
    "sig_lag_20": 20,
    # rolling windows
    "roll_mean_5": 5,
    "roll_std_5": 5,
    "slope_5yr": 5,
    "ratio_prior_max_5": 5,
    "slope_accel_5": 10,  # two 5-year windows: the current slope and the one 5 years back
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
    "autocorr_lag20": 60, # 40-year rolling correlation with the series 20 years earlier
    "drawdown_from_peak": math.inf,
    "sig_z_expanding": math.inf,
    "sig_vs_expanding_mean": math.inf,
    "years_since_peak": math.inf,
    "years_since_trough": math.inf,
    "years_since_first_appearance": math.inf,
}


# Accessors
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
            logger.warning(f"[{key}]: {items}")
    if not any(report.values()):
        logger.info(f"Registry OK: {len(declared)} features across {len(GROUPS)} groups.")
    return report
