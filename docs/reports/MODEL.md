# CarDekho valuation model

AutoVal estimates the historical advertised price of a used passenger vehicle in India, denominated in Indian rupees. Its eight inputs describe make, manufacturing year, distance travelled, fuel, transmission, ownership, engine displacement and maximum power. Paint in the configurator has no statistical role. The dataset and problem still require instructor approval.

## Reproducible data

Nehal Birla and collaborators published *Vehicle dataset* on Kaggle. AutoVal uses `Car details v3.csv` inside version 4 of the archive. It contains 8,128 listings and 13 columns. The publisher specifies the Open Database License for the database and the Database Contents License for its contents. The bundled original, digest, attribution and redistribution terms are in `backend/data/raw/cardekho-v4/`. The price unit is INR. [Kaggle version 4](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho/versions/4) · [Documentation of rupee target](https://egallic.fr/Enseignement/ML/ECB/book/_main.pdf)

The reference year is 2020, the latest model year in this snapshot. Inputs newer than 2020 cannot be valued through the API. The training sample does not measure today's market level, physical condition, geographic differences or a completed sale price. Rare makes, unusual vehicles and especially high-priced vehicles have limited representation. Use estimates for coursework and historical market comparisons. The app presents a point estimate without a confidence interval.

## Pipeline

| Stage | Implementation | Decision |
|---|---|---|
| Gather | `backend/pipeline/gather.py` | Load the local original or retrieve the pinned archive. Check its SHA-256 and each raw row with Pydantic. Log rejected line numbers and field names. |
| Clean | `backend/pipeline/clean.py` | Normalize whitespace and categories. Parse numeric engine and power values, extract canonical makes, remove duplicate feature-and-price observations. Apply a training-only upper odometer fence at Q3 + 3 × IQR. |
| Engineer | `backend/pipeline/features.py` | Derive vehicle age relative to 2020. Learn numeric medians, standardization and one-hot categories solely from the training frame. Missing mechanical measurements retain a listing's useful price information. |
| Model | `backend/pipeline/model.py` | Compare ridge regression, Extra Trees and histogram gradient boosting on a nested validation split. Model log(1 + price) to accommodate the skewed price distribution. Select by validation MAE in rupees, then refit on the outer training partition. |
| Evaluate | `backend/pipeline/evaluate.py` | Evaluate every held-out listing in rupees. Preserve actual and predicted prices and signed residuals. Store metrics, model, transforms, cleaning statistics, feature schema and release time together. |

Both splits reserve 20% of **unique feature groups**. Observations with the same eight inputs are grouped together so that their prices cannot leak across a boundary. This produces a slightly different row percentage. Seeds 42 and 43 select the outer and inner partitions. No fitted transformation uses holdout data. The holdout retains outliers, which helps quantify errors on unusual cars.

## First trained release

| Observation | Count |
|---|---:|
| Source rows | 8,128 |
| Invalid rows with a unitless zero for power | 6 |
| Valid rows | 8,122 |
| Duplicate observations removed | 1,232 |
| Cleaned rows before splitting | 6,890 |
| Initial development rows | 5,530 |
| Training odometer outliers above 280,000 km | 23 |
| Final fitted rows | 5,507 |
| Held-out rows | 1,360 |

Before deduplication, 215 valid observations lacked a usable displacement and 216 lacked power. After deduplication these counts fell to 205 and 206. The fitted pipeline replaces missing measurements with the corresponding training medians. The inner split used 4,405 training rows after odometer filtering and 1,106 validation rows.

| Candidate | Inner validation MAE (INR) |
|---|---:|
| Ridge regression | 99,655.49 |
| Extra Trees | 75,929.57 |
| Histogram gradient boosting | 75,557.16 |

| Held-out metric | Histogram gradient boosting |
|---|---:|
| R² | 0.890696 |
| MAE | ₹73,294.78 |
| RMSE | ₹150,902.37 |

MAE is the mean absolute error per listing. RMSE weights large mistakes more heavily. R² is dimensionless and measures the reduction in squared error relative to predicting the mean holdout price. A positive residual indicates underestimation because the chart uses actual price minus predicted price.

The release recorded here is `AV-20261209-171202303306`, evaluated on 9 December 2026 at 17:12 UTC. Subsequent retraining produces a fresh timestamp/version. The deterministic split and algorithms preserve reproducibility with the pinned dependencies.

## Reproduce or inspect

From the `backend` directory in PowerShell, after creating the Python 3.13 environment:

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pipeline.model
.\.venv\Scripts\python -m pytest pipeline -q
```

The command stages a complete new bundle, verifies it can be loaded and promotes it with a same-volume atomic replace. A failed train or failed staging verification preserves the previous active file. FastAPI loads the trusted project bundle at startup. A service that is already running needs its admin reload operation to activate an independently trained release.

The bundle at `backend/artifacts/valuation.joblib` contains the fitted scikit-learn pipeline, schema, release metadata and all 1,360 evaluation points. It can execute Python during deserialization, so its source must be trusted. The pipeline tests independently reproduce the evaluation, check group isolation, verify medians against the training partition and exercise valid and invalid prediction requests. All three tests passed for the first trained release.

This project used AI-assisted code generation. Dataset credit belongs to the original publishers. NumPy, pandas, Pydantic, joblib and scikit-learn provide statistical, validation and serialization implementations. The team should practice tracing one input through each stage and explaining the held-out errors before the viva.
