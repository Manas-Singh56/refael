from datetime import date, datetime
from typing import Any

from pydantic import BaseModel


class PatientCreate(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date
    medical_record_number: str
    sex: str
    genetic_profile: dict[str, str] = {}


class PatientUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None
    sex: str | None = None
    genetic_profile: dict[str, str] | None = None


class PatientResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    date_of_birth: date
    medical_record_number: str
    sex: str
    genetic_profile: dict[str, str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PatientListResponse(BaseModel):
    patients: list[PatientResponse]
    total: int


class GeneticSummaryItem(BaseModel):
    gene: str
    genotype: str
    phenotype: str
    description: str


class PatientDetailResponse(PatientResponse):
    genetic_summary: list[GeneticSummaryItem] = []
    analysis_count: int = 0
