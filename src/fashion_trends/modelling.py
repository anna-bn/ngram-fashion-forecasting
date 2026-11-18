"""Modelling: walk-forward evaluation of Ridge and XGBoost against the baselines.

The pipeline runs in four stages, each with a Makefile target and each writing
its output to `results/` so the next can pick it up:

  split    define the walk-forward folds
  train    fit a drift corrector and both models on each fold's training rows
  predict  apply them to each fold's test rows
  results  aggregate into a results table and an error plot

Within every fold the order matters:

  1. split with an embargo of one forecast horizon
  2. fit the drift corrector on the training rows only
  3. transform both targets with it
  4. fit the models on the training rows only
  5. score on the test rows

Steps 2 and 4 are both fitted inside the fold. Fitting either on the full panel
would let test-period information reach the training targets, which inflates
measured performance without improving anything a forecaster could actually do.

Both models are tuned inside each fold, for the same reason. Ridge uses RidgeCV,
with imputation and scaling in a Pipeline so they are also fitted per fold.
XGBoost is tuned on an inner validation window carved from the end of the
training rows, with the same embargo as the outer split, and then refitted on
all training rows with the selected settings.
"""

import itertools
import json
import logging
import os

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import config, features
from .drift import DriftCorrector, walk_forward_splits

logger = logging.getLogger(__name__)

TARGET = f"target_log_{config.FORECAST_HORIZON}"
MODELS = ["ridge", "xgb"]

RIDGE_ALPHAS = np.logspace(-2, 4, 25)

# XGBoost: settings searched on the inner validation window. The number of
# trees is chosen by early stopping rather than searched.
XGB_GRID = {"max_depth": [3, 4, 6], "min_child_weight": [10, 20, 50]}
XGB_FIXED = {
    "objective": "reg:absoluteerror",
    "learning_rate": 0.05,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "tree_method": "hist",
    "random_state": config.RANDOM_SEED,
    "n_jobs": -1,
}
XGB_MAX_TREES = 1000
XGB_EARLY_STOPPING = 50
INNER_VAL_SPAN = 5

SPLITS_PATH = os.path.join(config.RESULTS_DIR, "folds.csv")
MODELS_DIR = os.path.join(config.RESULTS_DIR, "models")
PREDICTIONS_PATH = os.path.join(config.RESULTS_DIR, "predictions.csv")
FOLD_RESULTS_PATH = os.path.join(config.RESULTS_DIR, "fold_results.csv")
PER_KEYWORD_PATH = os.path.join(config.RESULTS_DIR, "per_keyword_error.csv")
ERROR_PLOT_PATH = os.path.join(config.RESULTS_DIR, "error_distribution.png")


# shared helpers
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


def inner_split(
    train_df: pd.DataFrame,
    horizon: int = config.FORECAST_HORIZON,
    val_span: int = INNER_VAL_SPAN,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a fold's training rows into an inner training set and validation window.

    Mirrors the outer split: the validation window is the last `val_span` years
    of the training rows, separated from the inner training rows by an embargo
    of one horizon, so tuning never sees the outer test period.
    """
    cut = int(train_df["year"].max())
    inner_cut = cut - horizon - val_span
    inner_train = train_df[train_df["year"] <= inner_cut]
    inner_val = train_df[
        (train_df["year"] > inner_cut + horizon) & (train_df["year"] <= cut)
    ]
    return inner_train, inner_val


def fit_xgb(train_df: pd.DataFrame, feature_cols: list[str]) -> tuple[object, dict]:
    """Tune XGBoost on an inner validation window, then refit on all training rows.

    XGBoost handles missing values natively, so the features are passed
    unimputed. Returns the refitted model and the selected settings.
    """
    inner_train, inner_val = inner_split(train_df)
    drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(inner_train, TARGET)
    y_in = drift.transform(inner_train, TARGET)
    y_val = drift.transform(inner_val, TARGET)

    best = None
    for depth, weight in itertools.product(XGB_GRID["max_depth"], XGB_GRID["min_child_weight"]):
        model = xgb.XGBRegressor(
            **XGB_FIXED,
            max_depth=depth,
            min_child_weight=weight,
            n_estimators=XGB_MAX_TREES,
            early_stopping_rounds=XGB_EARLY_STOPPING,
            eval_metric="mae",
        )
        model.fit(inner_train[feature_cols], y_in,
                  eval_set=[(inner_val[feature_cols], y_val)], verbose=False)
        val_mae = model.best_score
        if best is None or val_mae < best["val_mae"]:
            best = {
                "max_depth": depth,
                "min_child_weight": weight,
                "n_estimators": model.best_iteration + 1,
                "val_mae": val_mae,
            }

    # Refit on every training row, with the outer fold's own drift correction
    outer_drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(train_df, TARGET)
    y_train = outer_drift.transform(train_df, TARGET)
    final = xgb.XGBRegressor(
        **XGB_FIXED,
        max_depth=best["max_depth"],
        min_child_weight=best["min_child_weight"],
        n_estimators=best["n_estimators"],
    )
    final.fit(train_df[feature_cols], y_train, verbose=False)
    return final, best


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


# stage 2: split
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
    logger.info(f"Folds:\n{folds.to_string(index=False)}")
    logger.info(f"Wrote {len(folds)} folds to '{SPLITS_PATH}'")


# stage 3: train
def train() -> None:
    """Fit a drift corrector, Ridge and XGBoost on each fold's training rows.

    All are saved per fold, so that prediction can run without refitting and
    the artefacts can be inspected.
    """
    if not os.path.exists(SPLITS_PATH):
        raise FileNotFoundError(f"Folds not found at '{SPLITS_PATH}'. Run the split stage first.")

    df = load_features()
    feature_cols = features.all_features()
    os.makedirs(MODELS_DIR, exist_ok=True)

    tuning = []
    for cut, train_df, _ in walk_forward_splits(
        df, config.CUTOFFS, horizon=config.FORECAST_HORIZON
    ):
        drift = DriftCorrector(horizon=config.FORECAST_HORIZON).fit(train_df, TARGET)
        y_train = drift.transform(train_df, TARGET).to_numpy()
        ridge = build_ridge().fit(train_df[feature_cols], y_train)
        xgb_model, xgb_params = fit_xgb(train_df, feature_cols)

        joblib.dump(
            {"ridge": ridge, "xgb": xgb_model, "drift": drift,
             "train_mean": float(y_train.mean()), "xgb_params": xgb_params},
            os.path.join(MODELS_DIR, f"fold_{cut}.joblib"),
        )
        tuning.append({"cutoff": cut, "ridge_alpha": ridge[-1].alpha_, **xgb_params})
        logger.info(
            f"Fold {cut}: fitted on {len(train_df)} rows, ridge alpha {ridge[-1].alpha_:.1f}, "
            f"xgb depth {xgb_params['max_depth']}, min_child_weight "
            f"{xgb_params['min_child_weight']}, {xgb_params['n_estimators']} trees"
        )

    pd.DataFrame(tuning).to_csv(os.path.join(MODELS_DIR, "tuning.csv"), index=False)
    with open(os.path.join(MODELS_DIR, "features.json"), "w") as f:
        json.dump(feature_cols, f, indent=2)
    logger.info(f"Wrote {len(config.CUTOFFS)} fold models to '{MODELS_DIR}'")


# stage 4: predict
def predict() -> None:
    """Apply each fold's fitted models to its test rows.

    Baseline predictions are produced alongside the models', so that the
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
        y_true = fitted["drift"].transform(test_df, TARGET).to_numpy()
        preds.append(pd.DataFrame({
            "cutoff": cut,
            "keyword": test_df["keyword"].to_numpy(),
            "year": test_df["year"].to_numpy(),
            "y_true": y_true,
            "y_pred_ridge": fitted["ridge"].predict(test_df[feature_cols]),
            "y_pred_xgb": fitted["xgb"].predict(test_df[feature_cols]),
            # predict no change, and predict the average historical change
            "y_persistence": 0.0,
            "y_hist_mean": fitted["train_mean"],
        }))
        logger.info(f"Fold {cut}: predicted {len(test_df)} rows")

    out = pd.concat(preds, ignore_index=True)
    out.to_csv(PREDICTIONS_PATH, index=False)
    logger.info(f"Wrote {len(out)} predictions to '{PREDICTIONS_PATH}'")


# stage 5: results
def per_keyword_error(preds: pd.DataFrame) -> pd.DataFrame:
    """Mean absolute error per keyword, for each model and the baseline.

    Rows are not independent: one keyword contributes many of them, with
    overlapping windows and overlapping targets. A pooled metric can therefore
    be carried by a handful of trajectories, so error is also reported per
    keyword.
    """
    errs = pd.DataFrame({"keyword": preds["keyword"]})
    for m in MODELS:
        errs[f"mae_{m}"] = (preds.y_true - preds[f"y_pred_{m}"]).abs()
    errs["mae_hist_mean"] = (preds.y_true - preds.y_hist_mean).abs()
    out = errs.groupby("keyword").mean()
    out.insert(0, "n", errs.groupby("keyword").size())
    return out.sort_values("mae_xgb", ascending=False)


def plot_errors(preds: pd.DataFrame, path: str) -> None:
    """Error distribution overall and by fold, one row per model."""
    # Imported here rather than at module level, so that the split, train and
    # predict stages do not depend on a plotting library.
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = {"ridge": "Ridge", "xgb": "XGBoost"}
    fig, ax = plt.subplots(len(MODELS), 2, figsize=(11, 3.4 * len(MODELS)), sharex="col")
    for row, m in enumerate(MODELS):
        err = preds.y_true - preds[f"y_pred_{m}"]
        err.hist(bins=80, ax=ax[row, 0])
        ax[row, 0].axvline(0, color="k", lw=0.8)
        ax[row, 0].set_title(f"{labels[m]}: prediction error")
        ax[row, 0].set_ylabel("observations")

        preds.assign(err=err).boxplot(column="err", by="cutoff", ax=ax[row, 1])
        ax[row, 1].axhline(0, color="k", lw=0.8)
        ax[row, 1].set_title(f"{labels[m]}: error by fold")
        ax[row, 1].set_ylabel("actual minus predicted")
        ax[row, 1].set_xlabel("")
    ax[-1, 0].set_xlabel("actual minus predicted")
    ax[-1, 1].set_xlabel("cutoff year")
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
        for m in MODELS:
            rows.append({
                "cutoff": cut,
                "model": m,
                "n_test": len(g),
                **{f"model_{k}": v for k, v in
                   score(g.y_true.to_numpy(), g[f"y_pred_{m}"].to_numpy()).items()},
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

    per_fold = fold_results.pivot(index="cutoff", columns="model",
                                  values=["model_mae", "gain_vs_hist_mean_pct"])
    per_fold.insert(0, "hist_mean_mae",
                    fold_results.groupby("cutoff").hist_mean_mae.first())
    logger.info(f"Per fold:\n{per_fold.round(4).to_string()}")

    summary = fold_results.groupby("model").agg(
        mae=("model_mae", "mean"),
        mae_sd=("model_mae", "std"),
        hist_mean_mae=("hist_mean_mae", "mean"),
        gain_pct=("gain_vs_hist_mean_pct", "mean"),
        gain_sd=("gain_vs_hist_mean_pct", "std"),
        folds_beating_baseline=("gain_vs_hist_mean_pct", lambda s: int((s > 0).sum())),
        dir_lift_pp=("dir_lift_pp", "mean"),
        r2=("model_r2", "mean"),
    ).round(4)
    logger.info(f"Mean across folds:\n{summary.to_string()}")

    by_keyword = per_keyword_error(preds)
    for m in MODELS:
        col = by_keyword[f"mae_{m}"]
        logger.info(
            f"Per-keyword MAE, {m}: median {col.median():.4f}, "
            f"worst {col.max():.4f} ({col.idxmax()}), best {col.min():.4f} ({col.idxmin()})"
        )

    fold_results.to_csv(FOLD_RESULTS_PATH, index=False)
    by_keyword.to_csv(PER_KEYWORD_PATH)
    plot_errors(preds, ERROR_PLOT_PATH)
    logger.info(f"Wrote results table, per-keyword error and error plot to '{config.RESULTS_DIR}'")
