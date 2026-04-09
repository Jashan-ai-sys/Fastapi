"""
Router: Patient endpoints.

All patient-related API routes are grouped here.
This keeps main.py clean and allows easy expansion with more routers.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from typing import Annotated, Optional, Literal

from app.database import get_db
from app.models import Patient
from app.schemas import PatientCreate, PatientUpdate, PatientResponse
from app.config import get_settings
import enum

settings = get_settings()

router = APIRouter(prefix="/patients", tags=["Patients"])


def _to_response(patient: Patient) -> PatientResponse:
    """Convert ORM model to response schema, coercing enums to strings."""
    data = {
        col.name: getattr(patient, col.name)
        for col in Patient.__table__.columns
    }
    # Convert enum values to plain strings
    for key, value in data.items():
        if isinstance(value, enum.Enum):
            data[key] = value.value
    return PatientResponse(**data)


# ---------------------------------------------------------------------------
# LIST — with filtering, sorting, and pagination
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[PatientResponse],
    summary="List patients with filters, sorting & pagination",
)
def list_patients(
    # --- Filters ---
    city: Annotated[Optional[str], Query(description="Filter by city (case-insensitive)")] = None,
    gender: Annotated[Optional[Literal["male", "female", "other"]], Query(description="Filter by gender")] = None,
    min_age: Annotated[Optional[int], Query(ge=0, description="Minimum age")] = None,
    max_age: Annotated[Optional[int], Query(le=120, description="Maximum age")] = None,
    verdict: Annotated[
        Optional[Literal["Underweight", "Normal weight", "Overweight", "Obese"]],
        Query(description="Filter by BMI verdict"),
    ] = None,
    # --- Sorting ---
    sort_by: Annotated[
        Literal["name", "age", "height", "weight", "city"],
        Query(description="Field to sort by"),
    ] = "name",
    order: Annotated[Literal["asc", "desc"], Query(description="Sort order")] = "asc",
    # --- Pagination ---
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    size: Annotated[
        int, Query(ge=1, le=settings.MAX_PAGE_SIZE, description="Items per page")
    ] = settings.DEFAULT_PAGE_SIZE,
    # --- DB session ---
    db: Session = Depends(get_db),
):
    """
    Retrieve patients with optional filtering, sorting, and pagination.

    ### Filters
    - **city**: case-insensitive partial match
    - **gender**: exact match (male / female / other)
    - **min_age / max_age**: age range
    - **verdict**: BMI category (applied post-query since it's computed)

    ### Sorting
    - **sort_by**: name, age, height, weight, city
    - **order**: asc or desc

    ### Pagination
    - **page**: 1-indexed page number
    - **size**: results per page (max 100)
    """
    query = db.query(Patient)

    # Apply filters
    if city:
        query = query.filter(Patient.city.ilike(f"%{city}%"))
    if gender:
        query = query.filter(Patient.gender == gender)
    if min_age is not None:
        query = query.filter(Patient.age >= min_age)
    if max_age is not None:
        query = query.filter(Patient.age <= max_age)

    # Apply sorting
    sort_column = getattr(Patient, sort_by)
    order_func = desc if order == "desc" else asc
    query = query.order_by(order_func(sort_column))

    # Pagination
    offset = (page - 1) * size
    patients = query.offset(offset).limit(size).all()

    # Convert to response models
    results = [_to_response(p) for p in patients]

    # Post-query filter: verdict (computed field, can't filter in SQL)
    if verdict:
        results = [r for r in results if r.verdict == verdict]

    return results


# ---------------------------------------------------------------------------
# GET by ID
# ---------------------------------------------------------------------------

@router.get(
    "/{patient_id}",
    response_model=PatientResponse,
    summary="Get a single patient by ID",
)
def get_patient(
    patient_id: str = Path(..., description="The patient ID", examples=["P001"]),
    db: Session = Depends(get_db),
):
    """Retrieve a single patient record by their unique ID."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient '{patient_id}' not found",
        )
    return _to_response(patient)


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new patient",
)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
):
    """Create a new patient record. Returns the created patient with computed BMI."""
    existing = db.query(Patient).filter(Patient.id == payload.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Patient '{payload.id}' already exists",
        )

    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return _to_response(patient)


# ---------------------------------------------------------------------------
# UPDATE (PATCH semantics — partial update)
# ---------------------------------------------------------------------------

@router.patch(
    "/{patient_id}",
    response_model=PatientResponse,
    summary="Update a patient (partial)",
)
def update_patient(
    payload: PatientUpdate,
    patient_id: str = Path(..., description="The patient ID", examples=["P001"]),
    db: Session = Depends(get_db),
):
    """Update one or more fields of an existing patient record."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient '{patient_id}' not found",
        )

    update_data = payload.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    for field, value in update_data.items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)
    return _to_response(patient)


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------

@router.delete(
    "/{patient_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a patient",
)
def delete_patient(
    patient_id: str = Path(..., description="The patient ID", examples=["P001"]),
    db: Session = Depends(get_db),
):
    """Delete a patient record by ID."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient '{patient_id}' not found",
        )

    db.delete(patient)
    db.commit()
    return {"message": f"Patient '{patient_id}' deleted successfully"}
