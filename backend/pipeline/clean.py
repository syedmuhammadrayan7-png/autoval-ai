"""Stage 2. Normalize source values, remove duplicates and learn an IQR filter on training rows."""
import logging

import pandas as pd

from .features import FEATURES

logger = logging.getLogger(__name__)


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    data = raw.copy()
    for column in data.select_dtypes(include=["object", "string"]):
        data[column] = data[column].str.replace(r"\s+", " ", regex=True).str.strip()
    data["brand"] = data["name"].str.split().str[0].replace({"Land": "Land Rover", "Ashok": "Ashok Leyland"})
    data["fuel"] = data["fuel"].str.title().replace({"Cng": "CNG", "Lpg": "LPG"})
    data["transmission"] = data["transmission"].str.title()
    data["owner"] = data["owner"].str.title()
    for source, dest in [("engine", "engine_cc"), ("max_power", "power_bhp")]:
        data[dest] = pd.to_numeric(data[source].str.extract(r"^([0-9.]+)", expand=False), errors="coerce")
        data.loc[data[dest] <= 0, dest] = float("nan")
    data = data[FEATURES + ["selling_price"]]
    missing = data.isna().sum()
    before = len(data)
    data = data.drop_duplicates().reset_index(drop=True)
    report = {
        "valid_count": before, "duplicates": before - len(data), "cleaned_count": len(data),
        "missing_before": {k: int(v) for k, v in missing.items() if v},
        "missing_after_dedup": {k: int(v) for k, v in data.isna().sum().items() if v},
    }
    logger.info("Cleaning summary %s", report)
    return data, report


def trim_training_outliers(train: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    # A wide upper fence on odometer readings preserves ordinary high-mileage cars.
    # Leave every held-out row in the evaluation, including difficult examples.
    q1, q3 = train["km_driven"].quantile([0.25, 0.75])
    upper = float(q3 + 3 * (q3 - q1))
    keep = train[train["km_driven"] <= upper]
    report = {"odometer_upper_fence": upper, "outliers_removed": len(train) - len(keep)}
    logger.info("Training IQR report %s", report)
    return keep, report
