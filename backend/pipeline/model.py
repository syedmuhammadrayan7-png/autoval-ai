"""Stage 4. Compare candidates on internal validation, refit the winner and promote atomically."""
import json
import logging
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from .clean import clean, trim_training_outliers
from .evaluate import evaluate
from .features import FEATURES, Specs, preprocessor
from .gather import ROOT, SOURCE, gather

ARTIFACTS = ROOT / "artifacts"
ACTIVE = ARTIFACTS / "valuation.joblib"
SEED = 42


def split(data: pd.DataFrame, seed: int):
    # Identical API-visible vehicles sometimes have different advertised prices.
    # Keep these together even if their original name/trim or price differs.
    groups = pd.util.hash_pandas_object(data[FEATURES], index=False)
    partition = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=seed)
    train, test = next(partition.split(data, groups=groups))
    return data.iloc[train], data.iloc[test]


def build_estimator(regressor):
    return Pipeline([
        ("features", preprocessor()),
        ("regression", TransformedTargetRegressor(regressor=regressor, func=np.log1p, inverse_func=np.expm1)),
    ])


def save_bundle(bundle: dict) -> None:
    ARTIFACTS.mkdir(exist_ok=True, parents=True)
    descriptor, filename = tempfile.mkstemp(suffix=".joblib", dir=ARTIFACTS)
    os.close(descriptor)
    staged = Path(filename)
    try:
        joblib.dump(bundle, staged, compress=3)
        checked = joblib.load(staged)
        if checked["version"] != bundle["version"]:
            raise RuntimeError("Staged model version verification failed")
        staged.replace(ACTIVE)
    finally:
        staged.unlink(missing_ok=True)


def train(*, persist: bool = True) -> dict:
    raw, gather_report = gather()
    data, cleaning_report = clean(raw)
    development, test = split(data, SEED)
    inner_train, validation = split(development, SEED + 1)
    inner_train, _ = trim_training_outliers(inner_train)
    train_data, outlier_report = trim_training_outliers(development)
    candidates = {
        "Ridge regression": Ridge(alpha=1.0),
        "Extra Trees": ExtraTreesRegressor(n_estimators=96, min_samples_leaf=2, n_jobs=2, random_state=SEED),
        "Histogram gradient boosting": HistGradientBoostingRegressor(
            max_iter=200, max_leaf_nodes=23, min_samples_leaf=12, early_stopping=False, random_state=SEED
        ),
    }
    scores = {}
    with threadpool_limits(limits=2):
        for label, regressor in candidates.items():
            candidate = build_estimator(regressor)
            candidate.fit(inner_train[FEATURES], inner_train.selling_price)
            estimates = candidate.predict(validation[FEATURES])
            scores[label] = float(mean_absolute_error(validation.selling_price, estimates))
        winner = min(scores, key=scores.get)
        estimator = build_estimator(candidates[winner])
        estimator.fit(train_data[FEATURES], train_data.selling_price)
        metrics = evaluate(test.selling_price, estimator.predict(test[FEATURES]))
    now = datetime.now(timezone.utc)
    version = now.strftime("AV-%Y%m%d-%H%M%S%f")
    stamp = now.isoformat()
    metrics.update(version=version, evaluated_at=stamp)
    metadata = {
        "version": version, "evaluated_at": stamp, "model_type": winner,
        "market": "India", "currency": "INR", "source": SOURCE, "reference_year": 2020,
        "raw_count": len(raw) + gather_report["invalid_count"], "cleaned_count": len(data),
        "train_count": len(train_data), "test_count": len(test), "features": FEATURES,
        "inner_train_count": len(inner_train), "validation_count": len(validation),
        "validation_mae": scores, "cleaning": {**gather_report, **cleaning_report, **outlier_report},
    }
    bundle = {"version": version, "metadata": metadata, "metrics": metrics,
              "estimator": estimator, "input_schema": Specs.model_json_schema()}
    if persist:
        save_bundle(bundle)
    return bundle


def load_bundle() -> dict:
    # Only load the project-owned artifact. Joblib is not a safe user upload format.
    return joblib.load(ACTIVE)


def predict(bundle: dict, specs: dict | Specs) -> float:
    vehicle = Specs.model_validate(specs)
    with threadpool_limits(limits=2):
        prediction = bundle["estimator"].predict(pd.DataFrame([vehicle.model_dump()]))[0]
    return round(float(prediction), 2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = train()
    summary = {key: value for key, value in result["metrics"].items() if key != "points"}
    print(json.dumps({"metadata": result["metadata"], "metrics": summary}, indent=2))
