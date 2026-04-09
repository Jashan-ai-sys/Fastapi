"""
SQLAlchemy ORM model for the Patient table.
This is the single source of truth for the database schema.
"""

from sqlalchemy import Column, String, Integer, Float, Enum as SAEnum
from app.database import Base
import enum


class GenderEnum(str, enum.Enum):
    """Allowed gender values."""
    male = "male"
    female = "female"
    other = "other"


class Patient(Base):
    """
    Patient database model.

    Stores core patient demographics and physical measurements.
    BMI and verdict are computed at the API layer (Pydantic schemas),
    not stored in the DB, keeping the schema normalized.
    """

    __tablename__ = "patients"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    city = Column(String, nullable=False, index=True)
    age = Column(Integer, nullable=False)
    gender = Column(SAEnum(GenderEnum), nullable=False)
    height = Column(Float, nullable=False)  # in meters
    weight = Column(Float, nullable=False)  # in kilograms

    def __repr__(self) -> str:
        return f"<Patient(id={self.id}, name={self.name}, city={self.city})>"
