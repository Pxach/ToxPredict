"""Request bodies. Anything not listed here is rejected (extra='forbid')."""
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import labels
from .config import settings

Sex = Literal["feminin", "masculin"]
Route = Literal["orale", "inhalation", "cutanee", "autre"]
Circumstance = Literal["suicidaire", "toxicomanie", "criminelle", "avortement"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LoginIn(Strict):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class ChangePasswordIn(Strict):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=1, max_length=256)


class PatientIn(Strict):
    """What the physician enters. Unknown values are sent as null."""
    symptoms: list[str] = Field(default_factory=list,
                                description="Registry symptom codes, in the order they appeared (first = first symptom)")
    age_years: Optional[float] = Field(default=None, ge=0, le=120)
    sex: Optional[Sex] = None
    region: Optional[str] = None
    route: Optional[Route] = None
    circumstance: Optional[Circumstance] = None

    @field_validator("symptoms")
    @classmethod
    def _symptoms(cls, v):
        if len(v) > settings.max_symptoms:
            raise ValueError(f"at most {settings.max_symptoms} symptoms")
        unknown = [s for s in v if s not in labels.SYMPTOMS]
        if unknown:
            raise ValueError("unknown symptom code")
        if len(set(v)) != len(v):
            raise ValueError("each symptom can be entered only once")
        return v

    @field_validator("region")
    @classmethod
    def _region(cls, v):
        if v is not None and v not in labels.REGIONS:
            raise ValueError("unknown region code")
        return v


class ExplainIn(PatientIn):
    target: Literal["type", "substance"] = "type"
    class_code: Optional[str] = Field(default=None, max_length=120,
                                      description="Class to explain; defaults to the most probable one")
