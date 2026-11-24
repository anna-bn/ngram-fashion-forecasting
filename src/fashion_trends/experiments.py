"""Experiments answering the three sub-questions.

  RQ1  input window: evaluate both models on features restricted by lookback
  RQ2  model comparison: paired test of per-keyword error across keywords, and
       which feature groups shift Ridge's predictions on the test rows
  RQ3  cyclicality: whether a 20-year cycle is present in the series, over the
       full period and the early period, checked first on simulated series, and
       whether the cyclicality features add predictive value

RQ1 and RQ3 re-run the full walk-forward evaluation for each condition, with the
same drift correction and in-fold tuning as the main pipeline, so conditions are
directly comparable. RQ2 reads the main pipeline's predictions.
"""

import json
import logging
import os

import joblib
import numpy as np
import pandas as pd
from scipy import stats

from . import config, features
from .drift import DriftCorrector, walk_forward_splits
from .modelling import (
    MODELS_DIR,
    PREDICTIONS_PATH,
    TARGET,
    build_ridge,
    fit_xgb,
    load_features,
    score,
)

logger = logging.getLogger(__name__)

OUT_DIR = os.path.join(config.RESULTS_DIR, "experiments")
WINDOWS = [5, 10, 15, 20, 60]

# RQ3 ablation: single features removed on their own, in addition to whole
# groups. autocorr_lag20 is the feature that most directly encodes a 20-year
# cycle, so its contribution is isolated from the rest of its group.
SINGLE_FEATURE_ABLATIONS = ["autocorr_lag20"]

# RQ3 presence test
MIN_NONZERO_SHARE = 0.9   # keywords with a nonzero frequency in at least this share of years
HIGHPASS_WINDOW = 41      # centred rolling mean removed to strip long-run trends
MAX_LAG = 40
N_SURROGATES = 500
# The earliest span where the 41-year centred filter gives values, ending before
# the weakening of the cycle reported after the 1980s (Zajdela et al., 2026).
EARLY_PERIOD = (1920, 1979)

# RQ3 simulated series, used to validate the signature check: trending series
# with persistent AR(1) noise, with and without a cycle.
SIM_N_SERIES = 1000
SIM_AR_COEF = 0.6
SIM_NOISE_SD = 0.3
SIM_TREND_SD = 0.02       # spread of the random linear trend, per year
SIM_CYCLE_AMPLITUDE = 0.8


# shared
def evaluate(
    df: pd.DataFrame, feature_cols: list[str], label: str, keep_errors: bool = False
) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    """Walk-forward evaluation of both models on one feature set.

    Mirrors the main pipeline: drift corrected and models fitted inside each
    fold, XGBoost tuned on an inner validation window. With `keep_errors`, the
    absolute error of every test row is also returned, for paired tests.
    """
    rows, errors = [], []
    for cut, train_df, test_df in walk_forward_splits(
        df, config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(train_df, TARGET)
        y_train = drift.transform(train_df, TARGET).to_numpy()
        y_test = drift.transform(test_df, TARGET).to_numpy()
        base_mae = np.abs(y_test - y_train.mean()).mean()

        ridge = build_ridge().fit(train_df[feature_cols], y_train)
        xgb_model, _ = fit_xgb(train_df, feature_cols)
        for name, model in [("ridge", ridge), ("xgb", xgb_model)]:
            pred = model.predict(test_df[feature_cols])
            s = score(y_test, pred)
            rows.append({
                "condition": label, "n_features": len(feature_cols), "cutoff": cut,
                "model": name, "mae": s["mae"], "hist_mean_mae": base_mae,
                "gain_pct": 100 * (base_mae - s["mae"]) / base_mae,
            })
            if keep_errors:
                errors.append(pd.DataFrame({
                    "condition": label, "model": name, "cutoff": cut,
                    "keyword": test_df["keyword"].to_numpy(),
                    "abs_error": np.abs(y_test - pred),
                }))
    if keep_errors:
        return pd.DataFrame(rows), pd.concat(errors, ignore_index=True)
    return pd.DataFrame(rows)


def summarise(folds: pd.DataFrame) -> pd.DataFrame:
    """Mean and spread across folds, one row per condition and model."""
    return folds.groupby(["condition", "model"], sort=False).agg(
        n_features=("n_features", "first"),
        mae=("mae", "mean"),
        gain_pct=("gain_pct", "mean"),
        gain_sd=("gain_pct", "std"),
        folds_beating_baseline=("gain_pct", lambda s: int((s > 0).sum())),
    ).round(4).reset_index()


def _plot(path, draw):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4))
    draw(ax)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close(fig)


# RQ1
def rq1() -> None:
    """Effect of the historical input window on predictive performance."""
    os.makedirs(OUT_DIR, exist_ok=True)
    df = load_features()

    conditions = [(f"{w} years", features.features_for_window(w)) for w in WINDOWS]
    conditions.append(("all features", features.all_features()))

    folds = []
    for label, cols in conditions:
        logger.info(f"RQ1: evaluating {label} ({len(cols)} features)")
        folds.append(evaluate(df, cols, label))
    folds = pd.concat(folds, ignore_index=True)
    summary = summarise(folds)

    folds.to_csv(os.path.join(OUT_DIR, "rq1_window_folds.csv"), index=False)
    summary.to_csv(os.path.join(OUT_DIR, "rq1_window.csv"), index=False)
    logger.info(f"RQ1 summary:\n{summary.to_string(index=False)}")

    def draw(ax):
        labels = summary.condition.unique()
        for m, name in [("ridge", "Ridge"), ("xgb", "XGBoost")]:
            s = summary[summary.model == m].set_index("condition").loc[labels]
            ax.plot(range(len(labels)), s.mae, marker="o", label=name)
        base = folds.groupby("condition", sort=False).hist_mean_mae.mean().loc[labels]
        ax.plot(range(len(labels)), base, ls="--", color="grey", label="historical mean")
        ax.set_xticks(range(len(labels)), labels)
        ax.set_xlabel("maximum lookback of features")
        ax.set_ylabel("mean MAE across folds")
        ax.legend()

    _plot(os.path.join(OUT_DIR, "rq1_window.png"), draw)
    logger.info(f"Wrote RQ1 results to '{OUT_DIR}'")


# RQ2
def rq2() -> None:
    """Paired comparison of models using per-keyword error.

    Rows within a keyword are not independent, so each keyword's mean absolute
    error is the unit of comparison, and a Wilcoxon signed-rank test is applied
    to the paired differences across keywords.
    """
    if not os.path.exists(PREDICTIONS_PATH):
        raise FileNotFoundError("Predictions not found. Run the predict stage first.")
    os.makedirs(OUT_DIR, exist_ok=True)
    p = pd.read_csv(PREDICTIONS_PATH)

    err = pd.DataFrame({
        "ridge": (p.y_true - p.y_pred_ridge).abs(),
        "xgb": (p.y_true - p.y_pred_xgb).abs(),
        "hist_mean": (p.y_true - p.y_hist_mean).abs(),
        "keyword": p.keyword,
    }).groupby("keyword").mean()

    rows = []
    for a, b in [("xgb", "ridge"), ("xgb", "hist_mean"), ("ridge", "hist_mean")]:
        diff = err[a] - err[b]
        test = stats.wilcoxon(err[a], err[b])
        rows.append({
            "comparison": f"{a} vs {b}",
            "n_keywords": len(diff),
            "median_mae_difference": round(diff.median(), 4),
            "share_keywords_better": round((diff < 0).mean(), 3),
            "wilcoxon_p": test.pvalue,
        })
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT_DIR, "rq2_significance.csv"), index=False)
    logger.info(f"RQ2, per-keyword paired comparison:\n{out.to_string(index=False)}")

    shift = ridge_prediction_shift()
    shift.to_csv(os.path.join(OUT_DIR, "rq2_ridge_shift.csv"))
    logger.info(f"RQ2, Ridge test minus training mean prediction, by group:\n{shift.round(3)}")


def ridge_prediction_shift() -> pd.DataFrame:
    """Which feature groups move Ridge's mean prediction between training and test rows.

    For a linear model, the mean prediction on the test rows differs from the
    mean on the training rows by the sum, over features, of each coefficient
    times the shift in that feature's transformed mean. Summed by group, one
    row per fold, with the total in the last column.
    """
    with open(os.path.join(MODELS_DIR, "features.json")) as f:
        cols = json.load(f)
    group = {c: g for g, cs in features.GROUPS.items() for c in cs}

    rows = {}
    for cut, train_df, test_df in walk_forward_splits(
        load_features(), config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        pipe = joblib.load(os.path.join(MODELS_DIR, f"fold_{cut}.joblib"))["ridge"]
        prep, ridge = pipe[:-1], pipe[-1]
        delta = prep.transform(test_df[cols]).mean(0) - prep.transform(train_df[cols]).mean(0)
        rows[cut] = pd.Series(ridge.coef_ * delta, index=cols).groupby(group).sum()

    out = pd.DataFrame(rows).T.rename_axis("cutoff")
    out["total"] = out.sum(axis=1)
    return out


# RQ3
def _highpass(s: pd.Series) -> pd.Series:
    """Remove long-run movement, keeping variation on shorter timescales."""
    return s - s.rolling(HIGHPASS_WINDOW, center=True).mean()


def _acf(x: np.ndarray, max_lag: int) -> np.ndarray:
    """Autocorrelation at lags 1..max_lag, for one series or a matrix of series.

    Missing values at the edges, left by the centred filter, are trimmed first.
    """
    x = np.atleast_2d(x)
    x = x[:, ~np.isnan(x).any(axis=0)]
    out = np.empty((x.shape[0], max_lag))
    for k in range(1, max_lag + 1):
        a, b = x[:, :-k], x[:, k:]
        a = a - a.mean(axis=1, keepdims=True)
        b = b - b.mean(axis=1, keepdims=True)
        out[:, k - 1] = (a * b).sum(1) / np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1))
    return out.squeeze()


def _ar1_surrogates(
    x: np.ndarray, length: int, n: int, rng: np.random.Generator
) -> np.ndarray:
    """Series with the same lag-1 persistence as `x` but no cycle.

    Generated at the original series length, so that after the same filtering
    they have exactly as many usable years as the observed series.
    """
    x = x[~np.isnan(x)]
    phi = np.clip(pd.Series(x).autocorr(1), -0.99, 0.99)
    out = np.empty((n, length))
    out[:, 0] = rng.normal(0, 1, n)
    for t in range(1, length):
        out[:, t] = phi * out[:, t - 1] + rng.normal(0, 1, n)
    return out


def _filtered_series(raw: pd.DataFrame, window: tuple[int, int] | None = None):
    """Yield (keyword, filtered series, original length) for well-measured keywords.

    Each series is log-transformed, interior gaps are interpolated, and long-run
    movement is removed with a high-pass filter, so that trends do not inflate
    autocorrelation at every lag. Keywords are selected and filtered on their
    full series; `window`, given as (first year, last year), then keeps only the
    filtered values inside it.
    """
    raw = raw.dropna(subset=["keyword"])
    share = raw.assign(nz=raw.frequency > 0).groupby("keyword").nz.mean()
    for kw in share[share >= MIN_NONZERO_SHARE].index:
        s = raw[raw.keyword == kw].sort_values("year").set_index("year").frequency
        logged = np.log(s.where(s > 0)).interpolate(limit_direction="both")
        filtered = _highpass(logged)
        if window is not None:
            filtered = filtered.loc[window[0]:window[1]]
        yield kw, filtered.to_numpy(), len(logged)


def cycle_signature(
    raw: pd.DataFrame,
    period: int = config.CYCLE_LENGTH,
    window: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Per keyword, whether the autocorrelation shows the signature of a cycle.

    A cycle of `period` years makes values half a period apart move in opposite
    directions and values a full period apart move together, so autocorrelation
    is negative at half the period and positive at the full period. Persistence
    without a cycle does not produce this ordering. The check needs no null
    model, which makes it robust to how persistent the series are.

    With `window`, the same keywords are selected and filtered on their full
    series, and autocorrelation is computed only on the filtered values inside
    the window, so a cycle confined to part of the period is not diluted.
    """
    half = period // 2
    rows = []
    for kw, x, _ in _filtered_series(raw, window):
        acf = _acf(x, period)
        rows.append({
            "keyword": kw,
            f"acf_lag{half}": acf[half - 1],
            f"acf_lag{period}": acf[period - 1],
            "signature": bool(acf[half - 1] < 0 < acf[period - 1]),
        })
    return pd.DataFrame(rows)


def simulate_panel(
    period: int | None = None, n: int = SIM_N_SERIES, seed: int = config.RANDOM_SEED
) -> pd.DataFrame:
    """Simulated series in the raw data format, optionally with a cycle of `period` years.

    Each series combines a random linear trend with persistent AR(1) noise, so
    trends and persistence are present without any cycle. The cycle, when
    added, has a random phase.
    """
    rng = np.random.default_rng(seed)
    years = np.arange(config.NGRAM_YEAR_START, config.NGRAM_YEAR_END + 1)
    panels = []
    for i in range(n):
        noise = np.zeros(len(years))
        for t in range(1, len(years)):
            noise[t] = SIM_AR_COEF * noise[t - 1] + rng.normal(0, SIM_NOISE_SD)
        trend = rng.normal(0, SIM_TREND_SD) * (years - years[0])
        cycle = (
            SIM_CYCLE_AMPLITUDE * np.sin(2 * np.pi * (years - rng.uniform(0, period)) / period)
            if period else 0
        )
        freq = np.exp(-16 + trend + noise + cycle)
        panels.append(pd.DataFrame({"keyword": f"sim{i}", "year": years, "frequency": freq}))
    return pd.concat(panels, ignore_index=True)


def _period_label(window: tuple[int, int]) -> str:
    return f"{window[0]} to {window[1]}"


def signature_validation(seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """How often the signature appears in simulated series with and without a cycle.

    The same simulated series are scored on their full length and then on
    EARLY_PERIOD only, giving reference rates for the shorter window. Rows for
    the early period are labelled with its years and follow the full length rows.
    """
    panels = {
        f"{config.CYCLE_LENGTH}-year cycle": simulate_panel(config.CYCLE_LENGTH, seed=seed),
        "no cycle": simulate_panel(None, seed=seed),
    }
    rows = []
    for window in [None, EARLY_PERIOD]:
        for label, panel in panels.items():
            sig = cycle_signature(panel, window=window)
            rows.append({
                "simulated": f"{label}, {_period_label(window)}" if window else label,
                "n_series": len(sig),
                "share_with_signature": sig.signature.mean(),
            })
    return pd.DataFrame(rows)


def ablation_significance(errors: pd.DataFrame) -> pd.DataFrame:
    """Paired test of each ablation against the full feature set.

    As in RQ2, rows within a keyword are not independent, so each keyword's
    mean absolute error is the unit, and a Wilcoxon signed-rank test is applied
    to the paired differences across keywords.
    """
    per_kw = errors.groupby(["condition", "model", "keyword"]).abs_error.mean()
    rows = []
    for (cond, model), s in per_kw.groupby(level=["condition", "model"], sort=False):
        if cond == "all features":
            continue
        s = s.droplevel(["condition", "model"])
        full = per_kw.loc[("all features", model)].loc[s.index]
        diff = s - full
        rows.append({
            "condition": cond,
            "model": model,
            "median_keyword_change": round(diff.median(), 4),
            "share_keywords_worse": round((diff > 0).mean(), 3),
            "wilcoxon_p": stats.wilcoxon(s, full).pvalue,
        })
    return pd.DataFrame(rows)


def cycle_presence(raw: pd.DataFrame, seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """For each lag, the share of keywords whose autocorrelation exceeds a no-cycle null.

    Each well-measured keyword is log-transformed and high-pass filtered, so
    that long-run trends do not inflate autocorrelation at every lag. Its
    autocorrelation is then compared, lag by lag, with the 95th percentile of
    AR(1) surrogates sharing its persistence. When the AR(1) model describes a
    series well, about 5% of keywords exceed the null at each lag and a cycle
    shows as an excess at its period. Real series can be more persistent than
    AR(1) at short lags, which raises the share at those lags without any
    cycle, so this profile is read by its shape across lags rather than against
    5%. `cycle_signature` is the primary test.
    """
    rng = np.random.default_rng(seed)
    exceed, acfs = [], []
    for _, x, length in _filtered_series(raw):
        obs = _acf(x, MAX_LAG)

        surrogates = _ar1_surrogates(x, length, N_SURROGATES, rng)
        filtered = pd.DataFrame(surrogates.T).rolling(HIGHPASS_WINDOW, center=True).mean()
        null = _acf(surrogates - filtered.to_numpy().T, MAX_LAG)
        exceed.append(obs > np.nanpercentile(null, 95, axis=0))
        acfs.append(obs)

    lags = np.arange(1, MAX_LAG + 1)
    return pd.DataFrame({
        "lag": lags,
        "share_exceeding_null": np.mean(exceed, axis=0),
        "mean_acf": np.nanmean(acfs, axis=0),
        "n_keywords": len(acfs),
    })


def rq3() -> None:
    """Presence of a 20-year cycle, and the predictive value of cyclicality features."""
    os.makedirs(OUT_DIR, exist_ok=True)

    # presence
    raw = pd.read_csv(config.NGRAM_RAW_PATH)
    sig = cycle_signature(raw)
    sig.to_csv(os.path.join(OUT_DIR, "rq3_cycle_signature.csv"), index=False)
    logger.info(
        f"RQ3 presence: {len(sig)} keywords; 20-year cycle signature "
        f"(autocorrelation negative at lag 10, positive at lag 20) in "
        f"{sig.signature.mean():.1%}; median autocorrelation at lag 10 "
        f"{sig.acf_lag10.median():+.3f}, at lag 20 {sig.acf_lag20.median():+.3f}"
    )

    validation = signature_validation()
    validation.to_csv(os.path.join(OUT_DIR, "rq3_signature_validation.csv"), index=False)
    logger.info(f"RQ3 signature on simulated series:\n{validation.to_string(index=False)}")

    early = cycle_signature(raw, window=EARLY_PERIOD)
    early.to_csv(os.path.join(OUT_DIR, "rq3_cycle_signature_early.csv"), index=False)
    span = _period_label(EARLY_PERIOD)
    rates = validation.set_index("simulated").share_with_signature
    logger.info(
        f"RQ3 presence, {span}: signature in {early.signature.sum()} of {len(early)} "
        f"keywords ({early.signature.mean():.1%}); simulated series "
        f"{rates[f'{config.CYCLE_LENGTH}-year cycle, {span}']:.1%} with a cycle, "
        f"{rates[f'no cycle, {span}']:.1%} without"
    )

    presence = cycle_presence(raw)
    presence.to_csv(os.path.join(OUT_DIR, "rq3_cycle_presence.csv"), index=False)
    p = presence.set_index("lag").share_exceeding_null
    logger.info(
        f"RQ3 lag profile, share above AR(1) null: lag 20 {p[20]:.1%}, "
        f"lags 15 to 25 {p.loc[15:25].mean():.1%}, lags 5 to 14 {p.loc[5:14].mean():.1%}"
    )

    def draw_presence(ax):
        p = presence[presence.lag >= 5]
        ax.bar(p.lag, p.share_exceeding_null, color=["C1" if lag == 20 else "C0" for lag in p.lag])
        ax.axhline(0.05, ls="--", color="grey", label="5% (expected if the AR(1) null fits)")
        ax.set_xlabel("lag (years)")
        ax.set_ylabel("share of keywords above null")
        ax.legend()

    _plot(os.path.join(OUT_DIR, "rq3_cycle_presence.png"), draw_presence)

    # predictive value: drop each group in turn
    df = load_features()
    conditions = [("all features", features.all_features())]
    for g in features.GROUPS:
        conditions.append((f"without {g}", features.features_excluding_groups([g])))
    for feat in SINGLE_FEATURE_ABLATIONS:
        conditions.append(
            (f"without {feat} only", [c for c in features.all_features() if c != feat])
        )

    folds, errors = [], []
    for label, cols in conditions:
        logger.info(f"RQ3: evaluating {label} ({len(cols)} features)")
        f, e = evaluate(df, cols, label, keep_errors=True)
        folds.append(f)
        errors.append(e)
    folds = pd.concat(folds, ignore_index=True)
    summary = summarise(folds)

    full = summary[summary.condition == "all features"].set_index("model").mae
    summary["mae_change_vs_all"] = (summary.mae - summary.model.map(full)).round(4)

    full_folds = folds[folds.condition == "all features"].set_index(["cutoff", "model"]).mae
    worse = folds.mae.to_numpy() > full_folds.loc[list(zip(folds.cutoff, folds.model))].to_numpy()
    summary = summary.merge(
        folds.assign(worse=worse).groupby(["condition", "model"], sort=False)
        .worse.sum().rename("folds_worse_than_all").reset_index(),
        on=["condition", "model"],
    )
    summary = summary.merge(
        ablation_significance(pd.concat(errors, ignore_index=True)),
        on=["condition", "model"], how="left",
    )
    folds.to_csv(os.path.join(OUT_DIR, "rq3_ablation_folds.csv"), index=False)
    summary.to_csv(os.path.join(OUT_DIR, "rq3_ablation.csv"), index=False)
    logger.info(f"RQ3 ablation:\n{summary.to_string(index=False)}")

    def draw_ablation(ax):
        s = summary[(summary.model == "xgb") & (summary.condition != "all features")]
        colors = ["C1" if ("cyclicality" in c or "autocorr" in c) else "C0" for c in s.condition]
        ax.barh(s.condition, s.mae_change_vs_all, color=colors)
        ax.axvline(0, color="k", lw=0.8)
        ax.set_xlabel("change in XGBoost MAE when features are removed (positive = they helped)")

    _plot(os.path.join(OUT_DIR, "rq3_ablation.png"), draw_ablation)
    logger.info(f"Wrote RQ3 results to '{OUT_DIR}'")
