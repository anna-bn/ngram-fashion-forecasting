"""Fold-aware corpus drift correction.

The Google Books corpus expands unevenly, so the absolute five-year log change
contains a large component shared by every keyword (about -0.38 in the early
1950s, +0.48 by 2006). Removing it is necessary, but *how* it is removed decides
whether the evaluation is honest.

Subtracting the per-year cross-sectional mean computed over the whole panel --
the obvious implementation -- leaks: the mean for test year 1986 is built from
every keyword's 1986->1991 change, which is test-period information that would
not exist at prediction time.

This module removes the same component using only information available at the
forecast origin. Standing at year T, an analyst knows every frequency up to T,
so the most recent *fully realised* drift is the one for origin year T - HORIZON
(its target landed at T). Drift for later origins has not happened yet and must
be projected. `DriftCorrector` fits on training rows, then projects forward with
a flat carry of the last few observed years -- deliberately the dullest possible
extrapolation, so that any measured skill belongs to the model rather than to a
clever drift forecast.

Expect worse headline numbers than the leaky version. That is the correct
outcome: the leaky figures were partly scoring knowledge of the future.
"""

import numpy as np
import pandas as pd


class DriftCorrector:
    """Estimate corpus-wide drift from training rows only, then apply it.

    Usage inside a walk-forward fold:

        dc = DriftCorrector(horizon=5).fit(train, "target_log_5")
        y_tr = dc.transform(train, "target_log_5")
        y_te = dc.transform(test, "target_log_5")   # projected, not observed

    Parameters
    ----------
    horizon:
        Forecast horizon in years. Only origin years whose target has fully
        landed by the training cutoff are treated as observed.
    n_recent:
        How many of the most recent observed years to average when projecting
        drift onto unseen years.
    """

    def __init__(self, horizon: int = 5, n_recent: int = 5):
        self.horizon = horizon
        self.n_recent = n_recent
        self.drift_by_year_: pd.Series | None = None
        self.projected_drift_: float | None = None
        self.last_observed_year_: int | None = None

    def fit(self, train: pd.DataFrame, target_col: str) -> "DriftCorrector":
        """Learn per-year drift from training rows with fully realised targets."""
        cutoff = int(train["year"].max())
        # A row at origin year t resolves at t + horizon. Standing at `cutoff`,
        # only origins up to cutoff - horizon have actually been observed.
        self.last_observed_year_ = cutoff - self.horizon

        observed = train[train["year"] <= self.last_observed_year_]
        if observed.empty:
            raise ValueError(
                "No fully realised training rows: training window is shorter "
                "than the forecast horizon."
            )

        self.drift_by_year_ = observed.groupby("year")[target_col].mean()

        recent = self.drift_by_year_.tail(self.n_recent)
        self.projected_drift_ = float(recent.mean())
        return self

    def transform(self, df: pd.DataFrame, target_col: str) -> pd.Series:
        """Subtract drift: observed value where known, projection elsewhere."""
        if self.drift_by_year_ is None:
            raise RuntimeError("Call fit() before transform().")

        drift = df["year"].map(self.drift_by_year_)
        drift = drift.fillna(self.projected_drift_)
        return df[target_col] - drift.to_numpy()

    def fit_transform(self, train: pd.DataFrame, target_col: str) -> pd.Series:
        return self.fit(train, target_col).transform(train, target_col)


def walk_forward_splits(
    df: pd.DataFrame, cutoffs: list[int], horizon: int = 5, test_span: int = 5
) -> list[tuple[int, pd.DataFrame, pd.DataFrame]]:
    """Yield (cutoff, train, test) with a horizon-width embargo between them.

    Training rows have origin year <= cutoff, so their targets land no later
    than cutoff + horizon. Test rows start at cutoff + horizon + 1, so no
    training target overlaps the test period.
    """
    splits = []
    for cut in cutoffs:
        train = df[df["year"] <= cut]
        test = df[
            (df["year"] > cut + horizon) & (df["year"] <= cut + horizon + test_span)
        ]
        if len(train) and len(test):
            splits.append((cut, train, test))
    return splits
