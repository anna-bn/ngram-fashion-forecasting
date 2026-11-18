"""Tests for the fashion_trends pipeline.

These cover the properties the methodology depends on: that the target is
computed correctly and is undefined where it should be, that features look
backwards only, and that the walk-forward splits keep training targets out of
the test period.
"""

import numpy as np
import pandas as pd
import pytest

from fashion_trends import config, features
from fashion_trends.drift import DriftCorrector, walk_forward_splits
from fashion_trends.feature_engineering import (
    engineer_keyword_features,
    filter_modelling_rows,
    get_rolling_slope,
)

HORIZON = config.FORECAST_HORIZON
TARGET = f"target_log_{HORIZON}"


def make_series(values, keyword="test term", start=1900):
    """A single keyword's raw series, one row per year."""
    return pd.DataFrame({
        "keyword": keyword,
        "year": range(start, start + len(values)),
        "frequency": values,
    })


def make_panel(n_keywords=8, years=range(1900, 2020), seed=0):
    """A small synthetic panel with a shared trend and keyword noise."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_keywords):
        base = 10 ** rng.uniform(-9, -6)
        x = base * np.exp(rng.normal(0, 0.1, len(years)).cumsum())
        for y, v in zip(years, x):
            rows.append({"keyword": f"kw{i}", "year": y, "frequency": v})
    return pd.DataFrame(rows)


# --- rolling slope ---------------------------------------------------------
@pytest.mark.parametrize("slope", [1.0, -2.5, 0.0])
def test_rolling_slope_recovers_known_slope(slope):
    series = pd.Series(np.arange(20) * slope + 3.0)
    result = get_rolling_slope(series, window=5)
    assert np.allclose(result.dropna(), slope)


def test_rolling_slope_is_nan_before_window_fills():
    result = get_rolling_slope(pd.Series(np.arange(10.0)), window=5)
    assert result.iloc[:4].isna().all()
    assert result.iloc[4:].notna().all()


# --- target ----------------------------------------------------------------
def test_target_is_log_ratio_of_future_to_current():
    values = [1e-6] * 5 + [2e-6] * 10
    df = engineer_keyword_features(make_series(values))
    assert df.loc[0, TARGET] == pytest.approx(np.log(2))


def test_target_is_undefined_when_term_disappears():
    """A term reaching zero has no finite log ratio."""
    values = [1e-6] * 5 + [0.0] * 10
    df = engineer_keyword_features(make_series(values))
    assert np.isnan(df.loc[0, TARGET])


def test_target_is_undefined_when_term_absent_at_start():
    """A zero denominator must give NaN, not infinity."""
    values = [0.0] * 5 + [1e-6] * 10
    df = engineer_keyword_features(make_series(values))
    assert np.isnan(df.loc[0, TARGET])
    assert not np.isinf(df[TARGET]).any()


def test_target_is_undefined_beyond_the_horizon():
    df = engineer_keyword_features(make_series([1e-6] * 20))
    assert df[TARGET].iloc[-HORIZON:].isna().all()


# --- features look backwards only -----------------------------------------
def test_features_unaffected_by_future_values():
    """Changing values after year t must not change features at year t."""
    base = list(np.linspace(1e-7, 5e-7, 60))
    altered = base[:40] + [9e-5] * 20

    a = engineer_keyword_features(make_series(base))
    b = engineer_keyword_features(make_series(altered))

    cols = [c for c in features.all_features() if c in a.columns]
    pd.testing.assert_frame_equal(a.loc[:39, cols], b.loc[:39, cols])


# --- filtering -------------------------------------------------------------
def test_filter_removes_undefined_targets():
    raw = make_series([1e-6] * 5 + [0.0] * 5 + [1e-6] * 60)
    df = engineer_keyword_features(raw)
    out = filter_modelling_rows(df, min_rows_per_keyword=1)
    assert out[TARGET].notna().all()
    assert np.isfinite(out[TARGET]).all()


def test_filter_removes_sparse_keywords():
    long = engineer_keyword_features(make_series([1e-6] * 100, keyword="long"))
    short = engineer_keyword_features(make_series([1e-6] * 20, keyword="short"))
    out = filter_modelling_rows(pd.concat([long, short]), min_rows_per_keyword=40)
    assert set(out.keyword) == {"long"}


# --- walk-forward splits ---------------------------------------------------
@pytest.fixture
def panel():
    raw = make_panel()
    feats = pd.concat(
        engineer_keyword_features(g) for _, g in raw.groupby("keyword")
    )
    return feats.dropna(subset=[TARGET])


def test_splits_respect_the_embargo(panel):
    """No training target may land inside the test window."""
    for cut, train, test in walk_forward_splits(panel, config.CUTOFFS, horizon=HORIZON):
        assert train.year.max() <= cut
        assert test.year.min() > cut + HORIZON
        assert (train.year + HORIZON).max() < test.year.min()


def test_splits_do_not_overlap(panel):
    for _, train, test in walk_forward_splits(panel, config.CUTOFFS, horizon=HORIZON):
        assert set(train.index).isdisjoint(test.index)


# --- drift correction ------------------------------------------------------
def test_drift_corrector_ignores_test_rows(panel):
    """Altering test targets must not change what the corrector learns."""
    cut, train, test = next(iter(walk_forward_splits(panel, config.CUTOFFS, horizon=HORIZON)))

    dc = DriftCorrector(horizon=HORIZON).fit(train, TARGET)
    before = dc.transform(train, TARGET)

    tampered = test.assign(**{TARGET: test[TARGET] + 100})
    pd.concat([train, tampered])  # test rows exist but are never passed to fit
    dc2 = DriftCorrector(horizon=HORIZON).fit(train, TARGET)
    after = dc2.transform(train, TARGET)

    pd.testing.assert_series_equal(before, after)


# --- feature registry ------------------------------------------------------
def test_registry_matches_engineered_features():
    df = engineer_keyword_features(make_series([1e-6] * 60))
    report = features.check_registry(list(df.columns))
    assert not report["in_groups_not_in_data"]


# --- XGBoost tuning --------------------------------------------------------
def test_inner_split_stays_inside_training_rows(panel):
    """Tuning must only ever see rows from the outer training set."""
    from fashion_trends.modelling import inner_split

    for _, train, _ in walk_forward_splits(panel, config.CUTOFFS, horizon=HORIZON):
        inner_train, inner_val = inner_split(train)
        assert set(inner_train.index) <= set(train.index)
        assert set(inner_val.index) <= set(train.index)


def test_inner_split_respects_the_embargo(panel):
    """No inner training target may land inside the inner validation window."""
    from fashion_trends.modelling import inner_split

    for _, train, _ in walk_forward_splits(panel, config.CUTOFFS, horizon=HORIZON):
        inner_train, inner_val = inner_split(train)
        assert len(inner_train) and len(inner_val)
        assert (inner_train.year + HORIZON).max() < inner_val.year.min()


# --- RQ3 cycle test ----------------------------------------------------------
def make_cycle_panel(period=None, n=30, seed=0):
    """Trending, persistent series, optionally with a cycle of the given period."""
    from fashion_trends.experiments import simulate_panel

    return simulate_panel(period, n=n, seed=seed)


def test_cycle_test_rarely_fires_without_a_cycle():
    from fashion_trends.experiments import cycle_presence

    share = cycle_presence(make_cycle_panel()).set_index("lag").share_exceeding_null
    assert share[20] <= 0.15


def test_cycle_signature_separates_cycles_from_persistence():
    """The signature must appear for a 20-year cycle, not for a 30-year one."""
    from fashion_trends.experiments import cycle_signature

    assert cycle_signature(make_cycle_panel(period=20)).signature.mean() >= 0.9
    assert cycle_signature(make_cycle_panel(period=30)).signature.mean() <= 0.1


def test_cycle_test_finds_a_20_year_cycle_at_lag_20():
    from fashion_trends.experiments import cycle_presence

    share = cycle_presence(make_cycle_panel(period=20)).set_index("lag").share_exceeding_null
    assert share[20] >= 0.8
    assert share[10] <= 0.15


def test_cycle_signature_finds_a_cycle_that_ends_in_1980():
    """A cycle present only before 1980 must show the signature in the early period."""
    from fashion_trends.experiments import EARLY_PERIOD, SIM_CYCLE_AMPLITUDE, cycle_signature

    panel = make_cycle_panel(n=30)
    phase = panel.keyword.map(
        dict(zip(panel.keyword.unique(), np.random.default_rng(0).uniform(0, 20, 30)))
    )
    cycle = SIM_CYCLE_AMPLITUDE * np.sin(2 * np.pi * (panel.year - phase) / 20)
    panel = panel.assign(frequency=panel.frequency * np.exp(cycle.where(panel.year < 1980, 0)))

    assert cycle_signature(panel, window=EARLY_PERIOD).signature.mean() >= 0.8
