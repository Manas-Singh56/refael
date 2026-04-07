from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.crud.crud_patient import crud_patient
from app.db.session import get_db
from app.models.user import User
from app.schemas.patient import (
    PatientCreate,
    PatientDetailResponse,
    PatientListResponse,
    PatientResponse,
    PatientUpdate,
    GeneticSummaryItem,
)
from app.services.pgx_analyzer import annotate_genetic_profile

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=PatientListResponse)
async def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patients = await crud_patient.get_multi(db, skip=skip, limit=limit, search=search)
    total = await crud_patient.count(db, search=search)
    return PatientListResponse(
        patients=[
            PatientResponse(
                id=str(p.id),
                first_name=p.first_name,
                last_name=p.last_name,
                date_of_birth=p.date_of_birth,
                medical_record_number=p.medical_record_number,
                sex=p.sex,
                genetic_profile=p.genetic_profile or {},
                created_at=p.created_at,
                updated_at=p.updated_at,
            )
            for p in patients
        ],
        total=total,
    )


@router.get("/{patient_id}", response_model=PatientDetailResponse)
async def get_patient(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = await crud_patient.get(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    genetic_summary = []
    if patient.genetic_profile:
        raw_summary = annotate_genetic_profile(patient.genetic_profile)
        genetic_summary = [GeneticSummaryItem(**item) for item in raw_summary]

    analysis_count = len(patient.analyses) if patient.analyses else 0

    return PatientDetailResponse(
        id=str(patient.id),
        first_name=patient.first_name,
        last_name=patient.last_name,
        date_of_birth=patient.date_of_birth,
        medical_record_number=patient.medical_record_number,
        sex=patient.sex,
        genetic_profile=patient.genetic_profile or {},
        created_at=patient.created_at,
        updated_at=patient.updated_at,
        genetic_summary=genetic_summary,
        analysis_count=analysis_count,
    )


@router.post("", response_model=PatientResponse, status_code=201)
async def create_patient(
    body: PatientCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = await crud_patient.get_by_mrn(db, body.medical_record_number)
    if existing:
        raise HTTPException(
            status_code=400, detail="Medical record number already exists"
        )
    patient = await crud_patient.create(db, obj_in=body)
    return PatientResponse(
        id=str(patient.id),
        first_name=patient.first_name,
        last_name=patient.last_name,
        date_of_birth=patient.date_of_birth,
        medical_record_number=patient.medical_record_number,
        sex=patient.sex,
        genetic_profile=patient.genetic_profile or {},
        created_at=patient.created_at,
        updated_at=patient.updated_at,
    )


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    body: PatientUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = await crud_patient.get(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    patient = await crud_patient.update(db, db_obj=patient, obj_in=body)
    return PatientResponse(
        id=str(patient.id),
        first_name=patient.first_name,
        last_name=patient.last_name,
        date_of_birth=patient.date_of_birth,
        medical_record_number=patient.medical_record_number,
        sex=patient.sex,
        genetic_profile=patient.genetic_profile or {},
        created_at=patient.created_at,
        updated_at=patient.updated_at,
    )


@router.delete("/{patient_id}", status_code=204)
async def delete_patient(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    success = await crud_patient.delete(db, patient_id)
    if not success:
        raise HTTPException(status_code=404, detail="Patient not found")
