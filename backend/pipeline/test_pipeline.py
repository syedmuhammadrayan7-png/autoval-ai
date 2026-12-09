"""Run from backend with python -m pytest pipeline after training the release artifact."""
import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

from .clean import clean, trim_training_outliers
from .evaluate import evaluate
from .features import FEATURES, Specs
from .gather import RawListing, gather
from .model import SEED, load_bundle, predict, split


@pytest.fixture(scope="module")
def snapshot():
    return gather()


def test_gather_integrity_and_invalid_record(snapshot):
    raw, info = snapshot
    assert info["raw_count"] == 8128
    assert len(raw) + info["invalid_count"] == info["raw_count"]
    with pytest.raises(ValidationError):
        RawListing.model_validate({**raw.iloc[0].to_dict(), "selling_price": -1})


def test_holdout_independence_and_saved_transformers(snapshot):
    data, report = clean(snapshot[0])
    dev, holdout = split(data, SEED)
    dev_groups = pd.util.hash_pandas_object(dev[FEATURES], index=False)
    test_groups = pd.util.hash_pandas_object(holdout[FEATURES], index=False)
    assert set(dev_groups).isdisjoint(test_groups)
    assert report["duplicates"] > 0
    train, fences = trim_training_outliers(dev)
    assert fences["outliers_removed"] > 0
    bundle = load_bundle()
    numeric = bundle["estimator"]["features"]["columns"].named_transformers_["numeric"]
    assert numeric["median"].statistics_[2] == train.engine_cc.median()
    assert numeric["median"].statistics_[3] == train.power_bhp.median()
    result = bundle["metrics"]
    actual = holdout.selling_price.to_numpy()
    estimated = bundle["estimator"].predict(holdout[FEATURES])
    reevaluation = evaluate(actual, estimated)
    assert len(result["points"]) == len(holdout) == result["sample_count"]
    for metric in ("r2", "mae", "rmse"):
        assert np.isclose(result[metric], reevaluation[metric])
    assert np.allclose([p["residual"] for p in result["points"]], actual - estimated)


def test_inference_schema_and_prediction():
    bundle = load_bundle()
    sample = dict(brand="Maruti", year=2015, km_driven=60000, fuel="Petrol",
                  transmission="Manual", owner="First Owner", engine_cc=1197, power_bhp=82)
    assert predict(bundle, sample) > 0
    assert predict(bundle, sample) == predict(bundle, Specs(**sample))
    with pytest.raises(ValidationError):
        Specs(**{**sample, "year": 2025})
    with pytest.raises(ValidationError):
        Specs(**{**sample, "paint": "silver"})
