"""Stage 3. Define the inference contract and fit identical transformations for train and serve."""
from typing import Literal

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

BRANDS = (
    "Ambassador", "Ashok Leyland", "Audi", "BMW", "Chevrolet", "Daewoo", "Datsun", "Fiat",
    "Force", "Ford", "Honda", "Hyundai", "Isuzu", "Jaguar", "Jeep", "Kia", "Land Rover",
    "Lexus", "MG", "Mahindra", "Maruti", "Mercedes-Benz", "Mitsubishi", "Nissan", "Opel",
    "Peugeot", "Renault", "Skoda", "Tata", "Toyota", "Volkswagen", "Volvo",
)
CATEGORIES = ["brand", "fuel", "transmission", "owner"]
NUMBERS = ["vehicle_age", "km_driven", "engine_cc", "power_bhp"]


class Specs(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)
    brand: str = Field(json_schema_extra={"enum": list(BRANDS)})
    year: int = Field(ge=1983, le=2020)
    km_driven: int = Field(ge=0, le=500000)
    fuel: Literal["Petrol", "Diesel", "CNG", "LPG"]
    transmission: Literal["Manual", "Automatic"]
    owner: Literal["First Owner", "Second Owner", "Third Owner", "Fourth & Above Owner", "Test Drive Car"]
    engine_cc: int = Field(ge=500, le=4000)
    power_bhp: float = Field(ge=10, le=450)

    @field_validator("brand")
    @classmethod
    def known_brand(cls, value: str) -> str:
        for brand in BRANDS:
            if value.casefold() == brand.casefold():
                return brand
        raise ValueError("Choose a make represented in the CarDekho dataset")


FEATURES = list(Specs.model_fields)


def engineer(frame: pd.DataFrame) -> pd.DataFrame:
    # The source is historical. Using today's year would change valuations each January.
    return frame.assign(vehicle_age=2020 - frame["year"])


def preprocessor() -> Pipeline:
    numeric = Pipeline([("median", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    transform = ColumnTransformer([
        ("numeric", numeric, NUMBERS),
        ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORIES),
    ])
    return Pipeline([("age", FunctionTransformer(engineer)), ("columns", transform)])
