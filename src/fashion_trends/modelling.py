"""Modelling: walk-forward evaluation of Ridge against the baselines.

Every fold repeats the same sequence, and the order matters:

  1. split with an embargo of one forecast horizon
  2. fit the drift corrector on the training rows only
  3. transform both targets with it
  4. fit the model on the training rows only
  5. score on the test rows

Steps 2 and 4 are both fitted inside the fold. Fitting either on the full panel
would let test-period information reach the training targets, which inflates
measured performance without improving anything a forecaster could actually do.

Ridge is tuned inside each fold with RidgeCV rather than once beforehand, for
the same reason. Imputation and scaling sit in a Pipeline so they are also
fitted per fold; imputing globally would leak test-period medians into
training.
"""

import os

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import config, features
from .drift import DriftCorrector, walk_forward_splits

TARGET = f"target_log_{config.FORECAST_HORIZON}"
RIDGE_ALPHAS = np.logspace(-2, 4, 25)


def build_ridge() -> object:
    """Ridge with imputation and scaling, all fitted per fold.

    Scaling matters here because the penalty acts on coefficients as they are,
    so features on larger scales would be penalised less. Imputation is needed
    because Ridge cannot take NaN; the median is taken from training rows only.
    """
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        RidgeCV(alphas=RIDGE_ALPHAS),
    )


def score(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Error metrics plus directional accuracy and the rate it must beat."""
    up = y_true > 0
    base_rate = max(up.mean(), 1 - up.mean())
    return {
        "mae": mean_absolute_error(y_true, y_pred),
        "mse": mean_squared_error(y_true, y_pred),
        "r2": r2_score(y_true, y_pred),
        "dir_acc": ((y_pred > 0) == up).mean(),
        "dir_base": base_rate,
        "pos_share": up.mean(),
    }


def evaluate(
    df: pd.DataFrame,
    feature_cols: list[str],
    cutoffs: list[int] = None,
    label: str = "ridge",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run walk-forward evaluation.

    Returns:
        (fold_results, predictions) — one row per fold, and every test-row
        prediction with its keyword, so error can be aggregated per keyword.
    """
    cutoffs = cutoffs or config.CUTOFFS
    rows, preds = [], []

    for cut, train, test in walk_forward_splits(
        df, cutoffs, horizon=config.FORECAST_HORIZON
    ):
        drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(train, TARGET)
        y_train = drift.transform(train, TARGET).to_numpy()
        y_test = drift.transform(test, TARGET).to_numpy()

        model = build_ridge().fit(train[feature_cols], y_train)
        y_pred = model.predict(test[feature_cols])

        # Baselines. After drift correction the training mean sits near zero,
        # so these two nearly coincide; both are kept because they answer
        # different questions (no change vs. the average historical change).
        persistence = np.zeros(len(y_test))
        hist_mean = np.full(len(y_test), y_train.mean())

        rows.append({
            "label": label,
            "cutoff": cut,
            "n_features": len(feature_cols),
            "n_train": len(train),
            "n_test": len(test),
            **{f"model_{k}": v for k, v in score(y_test, y_pred).items()},
            "persistence_mae": mean_absolute_error(y_test, persistence),
            "hist_mean_mae": mean_absolute_error(y_test, hist_mean),
            "alpha": model[-1].alpha_,
            "drift_projected": drift.projected_drift_,
        })
        preds.append(pd.DataFrame({
            "label": label, "cutoff": cut,
            "keyword": test["keyword"].to_numpy(),
            "year": test["year"].to_numpy(),
            "y_true": y_test, "y_pred": y_pred,
        }))

    fold_results = pd.DataFrame(rows)
    fold_results["gain_vs_hist_mean_pct"] = (
        100 * (fold_results.hist_mean_mae - fold_results.model_mae)
        / fold_results.hist_mean_mae
    )
    fold_results["dir_lift_pp"] = 100 * (
        fold_results.model_dir_acc - fold_results.model_dir_base
    )
    return fold_results, pd.concat(preds, ignore_index=True)


def per_keyword_error(preds: pd.DataFrame) -> pd.DataFrame:
    """Mean absolute error per keyword.

    Rows are not independent: one keyword contributes many of them, with
    overlapping windows and overlapping targets. A pooled metric can therefore
    be carried by a handful of trajectories, so error is also reported per
    keyword.
    """
    preds = preds.assign(abs_err=(preds.y_true - preds.y_pred).abs())
    return (
        preds.groupby("keyword")
        .agg(n=("abs_err", "size"), mae=("abs_err", "mean"))
        .sort_values("mae", ascending=False)
    )


def summarise(fold_results: pd.DataFrame) -> pd.DataFrame:
    """Collapse folds to one row per condition, keeping the spread."""
    return (
        fold_results.groupby("label")
        .agg(
            folds=("cutoff", "count"),
            n_features=("n_features", "first"),
            mae=("model_mae", "mean"),
            mae_sd=("model_mae", "std"),
            hist_mean_mae=("hist_mean_mae", "mean"),
            gain_pct=("gain_vs_hist_mean_pct", "mean"),
            gain_sd=("gain_vs_hist_mean_pct", "std"),
            dir_lift_pp=("dir_lift_pp", "mean"),
            r2=("model_r2", "mean"),
        )
        .round(4)
    )


def run() -> None:
    """Evaluate Ridge on the full feature set and write results to disk."""
    if not os.path.exists(config.FEATURES_PATH):
        raise FileNotFoundError(
            f"Feature table not found at '{config.FEATURES_PATH}'. "
            "Run the feature engineering stage first."
        )

    df = pd.read_csv(config.FEATURES_PATH).dropna(subset=[TARGET])
    print(f"Loaded {len(df)} rows across {df['keyword'].nunique()} keywords.\n")

    report = features.check_registry(list(df.columns))
    if any(report.values()):
        raise ValueError(
            "Feature registry does not match the feature table; see warnings above."
        )

    feature_cols = features.all_features()
    fold_results, preds = evaluate(df, feature_cols)

    print("\nPer fold:")
    print(
        fold_results[[
            "cutoff", "n_test", "hist_mean_mae", "model_mae",
            "gain_vs_hist_mean_pct", "model_dir_acc", "model_dir_base", "alpha",
        ]].round(4).to_string(index=False)
    )

    print("\nSummary:")
    print(summarise(fold_results).to_string())

    by_keyword = per_keyword_error(preds)
    print(f"\nPer-keyword MAE: median {by_keyword.mae.median():.4f}, "
          f"worst {by_keyword.mae.max():.4f} ({by_keyword.index[0]}), "
          f"best {by_keyword.mae.min():.4f} ({by_keyword.index[-1]})")

    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    fold_results.to_csv(os.path.join(config.RESULTS_DIR, "ridge_folds.csv"), index=False)
    preds.to_csv(os.path.join(config.RESULTS_DIR, "ridge_predictions.csv"), index=False)
    by_keyword.to_csv(os.path.join(config.RESULTS_DIR, "ridge_per_keyword.csv"))
    print(f"\nWrote results to '{config.RESULTS_DIR}'")
