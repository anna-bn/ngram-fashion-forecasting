"""Modelling: walk-forward evaluation of Ridge against the baselines.

The pipeline runs in four stages, each with a Makefile target and each writing
its output to `results/` so the next can pick it up:

  split    define the walk-forward folds
  train    fit a drift corrector and a model on each fold's training rows
  predict  apply them to each fold's test rows
  results  aggregate into a results table and an error plot

Within every fold the order matters:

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

import json
import os

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import config, features
from .drift import DriftCorrector, walk_forward_splits

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TARGET = f"target_log_{config.FORECAST_HORIZON}"
RIDGE_ALPHAS = np.logspace(-2, 4, 25)

SPLITS_PATH = os.path.join(config.RESULTS_DIR, "folds.csv")
MODELS_DIR = os.path.join(config.RESULTS_DIR, "models")
PREDICTIONS_PATH = os.path.join(config.RESULTS_DIR, "predictions.csv")
FOLD_RESULTS_PATH = os.path.join(config.RESULTS_DIR, "fold_results.csv")
PER_KEYWORD_PATH = os.path.join(config.RESULTS_DIR, "per_keyword_error.csv")
ERROR_PLOT_PATH = os.path.join(config.RESULTS_DIR, "error_distribution.png")


# --- shared helpers --------------------------------------------------------
def load_features() -> pd.DataFrame:
    """Read the feature table and check it matches the declared registry."""
    if not os.path.exists(config.FEATURES_PATH):
        raise FileNotFoundError(
            f"Feature table not found at '{config.FEATURES_PATH}'. "
            "Run the feature engineering stage first."
        )
    df = pd.read_csv(config.FEATURES_PATH).dropna(subset=[TARGET])

    report = features.check_registry(list(df.columns))
    if any(report.values()):
        raise ValueError(
            "Feature registry does not match the feature table; see warnings above."
        )
    return df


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
    return {
        "mae": mean_absolute_error(y_true, y_pred),
        "mse": mean_squared_error(y_true, y_pred),
        "r2": r2_score(y_true, y_pred),
        "dir_acc": ((y_pred > 0) == up).mean(),
        "dir_base": max(up.mean(), 1 - up.mean()),
        "pos_share": up.mean(),
    }


# --- stage 2: split --------------------------------------------------------
def split() -> None:
    """Define the walk-forward folds and record their boundaries.

    Each fold trains on rows up to its cutoff and tests on a window beginning
    one forecast horizon later, so that no training target overlaps the test
    period.
    """
    df = load_features()
    os.makedirs(config.RESULTS_DIR, exist_ok=True)

    rows = []
    for cut, train, test in walk_forward_splits(
        df, config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        rows.append({
            "cutoff": cut,
            "train_year_max": int(train.year.max()),
            "test_year_min": int(test.year.min()),
            "test_year_max": int(test.year.max()),
            "n_train": len(train),
            "n_test": len(test),
        })

    folds = pd.DataFrame(rows)
    folds.to_csv(SPLITS_PATH, index=False)
    print(folds.to_string(index=False))
    print(f"\nWrote {len(folds)} folds to '{SPLITS_PATH}'")


# --- stage 3: train --------------------------------------------------------
def train() -> None:
    """Fit a drift corrector and a Ridge model on each fold's training rows.

    Both are saved per fold, so that prediction can run without refitting and
    the artefacts can be inspected.
    """
    if not os.path.exists(SPLITS_PATH):
        raise FileNotFoundError(f"Folds not found at '{SPLITS_PATH}'. Run the split stage first.")

    df = load_features()
    feature_cols = features.all_features()
    os.makedirs(MODELS_DIR, exist_ok=True)

    for cut, train_df, _ in walk_forward_splits(
        df, config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(train_df, TARGET)
        y_train = drift.transform(train_df, TARGET).to_numpy()
        model = build_ridge().fit(train_df[feature_cols], y_train)

        joblib.dump(
            {"model": model, "drift": drift, "train_mean": float(y_train.mean())},
            os.path.join(MODELS_DIR, f"fold_{cut}.joblib"),
        )
        print(f"fold {cut}: fitted on {len(train_df)} rows, alpha {model[-1].alpha_:.1f}")

    with open(os.path.join(MODELS_DIR, "features.json"), "w") as f:
        json.dump(feature_cols, f, indent=2)
    print(f"\nWrote {len(config.CUTOFFS)} models to '{MODELS_DIR}'")


# --- stage 4: predict ------------------------------------------------------
def predict() -> None:
    """Apply each fold's fitted model to its test rows.

    Baseline predictions are produced alongside the model's, so that the
    results stage can compare them without refitting anything.
    """
    if not os.path.exists(MODELS_DIR):
        raise FileNotFoundError(f"Models not found at '{MODELS_DIR}'. Run the train stage first.")

    df = load_features()
    with open(os.path.join(MODELS_DIR, "features.json")) as f:
        feature_cols = json.load(f)

    preds = []
    for cut, _, test_df in walk_forward_splits(
        df, config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        fitted = joblib.load(os.path.join(MODELS_DIR, f"fold_{cut}.joblib"))
        drift, model = fitted["drift"], fitted["model"]

        y_true = drift.transform(test_df, TARGET).to_numpy()
        preds.append(pd.DataFrame({
            "cutoff": cut,
            "keyword": test_df["keyword"].to_numpy(),
            "year": test_df["year"].to_numpy(),
            "y_true": y_true,
            "y_pred": model.predict(test_df[feature_cols]),
            # predict no change, and predict the average historical change
            "y_persistence": 0.0,
            "y_hist_mean": fitted["train_mean"],
        }))
        print(f"fold {cut}: predicted {len(test_df)} rows")

    out = pd.concat(preds, ignore_index=True)
    out.to_csv(PREDICTIONS_PATH, index=False)
    print(f"\nWrote {len(out)} predictions to '{PREDICTIONS_PATH}'")


# --- stage 5: results ------------------------------------------------------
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


def plot_errors(preds: pd.DataFrame, path: str) -> None:
    """Error distribution overall and by fold."""
    err = preds.y_true - preds.y_pred

    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    err.hist(bins=80, ax=ax[0])
    ax[0].axvline(0, color="k", lw=0.8)
    ax[0].set_title("Prediction error")
    ax[0].set_xlabel("actual minus predicted")

    preds.assign(err=err).boxplot(column="err", by="cutoff", ax=ax[1])
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_title("Error by fold")
    ax[1].set_xlabel("cutoff year")
    ax[1].set_ylabel("actual minus predicted")
    fig.suptitle("")

    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close(fig)


def results() -> None:
    """Aggregate predictions into a results table and an error plot."""
    if not os.path.exists(PREDICTIONS_PATH):
        raise FileNotFoundError(
            f"Predictions not found at '{PREDICTIONS_PATH}'. Run the predict stage first."
        )
    preds = pd.read_csv(PREDICTIONS_PATH)

    rows = []
    for cut, g in preds.groupby("cutoff"):
        rows.append({
            "cutoff": cut,
            "n_test": len(g),
            **{f"model_{k}": v for k, v in score(g.y_true.to_numpy(), g.y_pred.to_numpy()).items()},
            "persistence_mae": mean_absolute_error(g.y_true, g.y_persistence),
            "hist_mean_mae": mean_absolute_error(g.y_true, g.y_hist_mean),
        })

    fold_results = pd.DataFrame(rows)
    fold_results["gain_vs_hist_mean_pct"] = (
        100 * (fold_results.hist_mean_mae - fold_results.model_mae)
        / fold_results.hist_mean_mae
    )
    fold_results["dir_lift_pp"] = 100 * (
        fold_results.model_dir_acc - fold_results.model_dir_base
    )

    print("Per fold:")
    print(fold_results[[
        "cutoff", "n_test", "hist_mean_mae", "model_mae",
        "gain_vs_hist_mean_pct", "model_dir_acc", "model_dir_base",
    ]].round(4).to_string(index=False))

    print("\nMean across folds:")
    print(fold_results[[
        "model_mae", "persistence_mae", "hist_mean_mae",
        "gain_vs_hist_mean_pct", "dir_lift_pp", "model_r2",
    ]].mean().round(4).to_string())

    by_keyword = per_keyword_error(preds)
    print(f"\nPer-keyword MAE: median {by_keyword.mae.median():.4f}, "
          f"worst {by_keyword.mae.max():.4f} ({by_keyword.index[0]}), "
          f"best {by_keyword.mae.min():.4f} ({by_keyword.index[-1]})")

    fold_results.to_csv(FOLD_RESULTS_PATH, index=False)
    by_keyword.to_csv(PER_KEYWORD_PATH)
    plot_errors(preds, ERROR_PLOT_PATH)
    print(f"\nWrote results table, per-keyword error and error plot to '{config.RESULTS_DIR}'")
