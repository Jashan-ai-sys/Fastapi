"""
Pydantic schemas for request/response validation.
Separates API contracts from database models.
"""

from pydantic import BaseModel, Field, computed_field, field_validator
from typing import Annotated, Literal, Optional
import enum


# ---------------------------------------------------------------------------
# Response schema (what the API returns)
# ---------------------------------------------------------------------------

class PatientResponse(BaseModel):
    """Full patient record returned by the API, including computed fields."""

    id: Annotated[str, Field(..., description="Unique patient identifier", examples=["P001"])]
    name: Annotated[str, Field(..., description="Full name of the patient", examples=["John Doe"])]
    city: Annotated[str, Field(..., description="City of residence", examples=["New York"])]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age in years", examples=[30])]
    gender: Annotated[
        Literal["male", "female", "other"],
        Field(..., description="Gender of the patient", examples=["male"]),
    ]
    height: Annotated[float, Field(..., gt=0, description="Height in meters", examples=[1.75])]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kilograms", examples=[70.5])]

    @field_validator("gender", mode="before")
    @classmethod
    def coerce_gender_enum(cls, v):
        """Convert SQLAlchemy GenderEnum to plain string."""
        if isinstance(v, enum.Enum):
            return v.value
        return v

    @computed_field
    @property
    def bmi(self) -> float:
        """Body Mass Index = weight / height squared"""
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        """WHO BMI classification."""
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal weight"
        elif self.bmi < 30:
            return "Overweight"
        return "Obese"

    class Config:
        from_attributes = True  # Allows ORM -> Pydantic conversion


# ---------------------------------------------------------------------------
# Create schema (what the client sends to create a patient)
# ---------------------------------------------------------------------------

class PatientCreate(BaseModel):
    """Schema for creating a new patient. All fields required."""

    id: Annotated[str, Field(..., min_length=1, max_length=10, description="Unique patient ID", examples=["P001"])]
    name: Annotated[str, Field(..., min_length=1, max_length=100, description="Full name", examples=["John Doe"])]
    city: Annotated[str, Field(..., min_length=1, max_length=100, description="City of residence", examples=["New York"])]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age in years", examples=[30])]
    gender: Annotated[
        Literal["male", "female", "other"],
        Field(..., description="Gender", examples=["male"]),
    ]
    height: Annotated[float, Field(..., gt=0, lt=3.0, description="Height in meters", examples=[1.75])]
    weight: Annotated[float, Field(..., gt=0, lt=500, description="Weight in kg", examples=[70.5])]


# ---------------------------------------------------------------------------
# Update schema (partial updates via PATCH semantics)
# ---------------------------------------------------------------------------

class PatientUpdate(BaseModel):
    """Schema for updating a patient. All fields optional (PATCH semantics)."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, gt=0, lt=120)
    gender: Optional[Literal["male", "female", "other"]] = None
    height: Optional[float] = Field(None, gt=0, lt=3.0)
    weight: Optional[float] = Field(None, gt=0, lt=500)
