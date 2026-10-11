"""Fold-aware removal of the component of change shared across all keywords.

Terms rise and fall together to some extent, and that shared movement is not
specific to any one term. It is estimated from training rows only, since
measuring it across the whole dataset would use information from after the
point being forecast.
"""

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
        Forecast horizon in years. A year's value is treated as observed only
        once its target has landed within the training window.
    n_recent:
        Number of recent observed years averaged to project onto later years.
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
