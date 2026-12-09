"""Stage 5. Evaluate all untouched holdout listings and preserve points for the secure charts."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate(actual, predicted) -> dict:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if not np.isfinite(predicted).all():
        raise ValueError("Non-finite predictions prevent model promotion")
    return {
        "r2": float(r2_score(actual, predicted)),
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "sample_count": len(actual), "currency": "INR",
        "points": [
            {"actual": float(a), "predicted": float(p), "residual": float(a - p)}
            for a, p in zip(actual, predicted, strict=True)
        ],
    }
