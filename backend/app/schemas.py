"""HTTP input and output contracts."""
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Literal
from pipeline.features import Specs

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Register(Strict):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

    @field_validator("password")
    @classmethod
    def strength(cls, value):
        if not (any(c.islower() for c in value) and any(c.isupper() for c in value) and any(c.isdigit() for c in value)):
            raise ValueError("Include a lowercase letter, uppercase letter and number")
        return value

class Profile(Strict):
    name: str = Field(min_length=2, max_length=80)

class AdminEdit(Strict):
    role: Literal["admin","user"]
    active: bool

class Vehicle(Strict):
    name: str = Field(min_length=1, max_length=80)
    specs: Specs
    paint: str = Field(default="#acb2ba", pattern=r"^#[0-9a-fA-F]{6}$")

class Prediction(BaseModel):
    id: str
    amount: float
    currency: str
    version: str
    timestamp: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
