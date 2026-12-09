"""Stage 1. Fetch the licensed Kaggle snapshot, verify its digest and validate raw records."""
import csv
import hashlib
import io
import logging
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/cardekho-v4/Car details v3.csv"
SOURCE = "https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho/versions/4"
DOWNLOAD = "https://www.kaggle.com/api/v1/datasets/download/nehalbirla/vehicle-dataset-from-cardekho?datasetVersionNumber=4"
DIGEST = "1b2a30b2f36fd246366773fe5375399692f1a113890ad2a6d464b8c8deaadadb"
logger = logging.getLogger(__name__)


class RawListing(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1)
    year: int = Field(ge=1886, le=2020)
    selling_price: int = Field(gt=0)
    km_driven: int = Field(ge=0)
    fuel: str = Field(min_length=1)
    seller_type: str
    transmission: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    mileage: str
    engine: str
    max_power: str
    torque: str
    seats: str

    @field_validator("engine", "max_power")
    @classmethod
    def check_units(cls, value: str) -> str:
        # Blank measurements and the source's bare 'bhp' marker are missing.
        if value and value.lower() != "bhp" and not re.fullmatch(r"[\d.]+\s*(?:cc|bhp)", value, re.I):
            raise ValueError("unexpected measurement")
        return value


def gather() -> tuple[pd.DataFrame, dict]:
    if RAW.exists():
        content = RAW.read_bytes()
    else:
        with urllib.request.urlopen(DOWNLOAD, timeout=60) as response:
            with zipfile.ZipFile(io.BytesIO(response.read())) as archive:
                content = archive.read(RAW.name)
    if hashlib.sha256(content).hexdigest() != DIGEST:
        raise ValueError("CarDekho file differs from the documented v4 snapshot")
    if not RAW.exists():
        RAW.parent.mkdir(exist_ok=True, parents=True)
        RAW.write_bytes(content)

    records = []
    rejected = []
    for line, source in enumerate(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))), 2):
        try:
            records.append(RawListing.model_validate(source).model_dump())
        except ValidationError as error:
            problems = [str(e["loc"][0]) for e in error.errors()]
            rejected.append({"line": line, "fields": problems})
            logger.warning("Rejected CSV line %s, invalid fields %s", line, problems)
    return pd.DataFrame(records), {
        "raw_count": len(records) + len(rejected), "invalid_count": len(rejected),
        "rejected": rejected, "sha256": DIGEST,
    }
