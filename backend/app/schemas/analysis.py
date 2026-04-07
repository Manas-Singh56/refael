from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AnalysisRequest(BaseModel):
    patient_id: str
    drug_id: str


class QuickCheckRequest(BaseModel):
    """For consumer drug checker — no patient record needed."""
    genetic_profile: dict[str, str]  # e.g. {"CYP2D6": "*4/*4"}
    drug_id: str


class MultiDrugAnalysisRequest(BaseModel):
    patient_id: str
    drug_ids: list[str]


class MultiDrugQuickCheckRequest(BaseModel):
    genetic_profile: dict[str, str]
    drug_ids: list[str]


class AffectedGeneDetail(BaseModel):
    gene: str
    genotype: str
    phenotype: str
    risk_level: str
    recommendation: str


class AnalysisResponse(BaseModel):
    id: str
    patient_id: str
    drug_id: str
    status: str
    risk_level: str
    recommendations: str | None
    affected_genes: list[dict[str, Any]] | None
    llm_summary: str | None
    created_at: datetime
    patient_name: str | None = None
    drug_name: str | None = None

    model_config = {"from_attributes": True}


class AnalysisListResponse(BaseModel):
    analyses: list[AnalysisResponse]
    total: int


class AlternativeDrug(BaseModel):
    drug_id: str
    drug_name: str
    generic_name: str
    drug_class: str
    risk_level: str
    recommendation: str


class QuickCheckResponse(BaseModel):
    drug_id: str
    drug_name: str
    risk_level: str
    affected_genes: list[dict[str, Any]]
    recommendations: str
    summary: str
    alternatives: list[AlternativeDrug] = []


class SingleDrugResult(BaseModel):
    drug_id: str
    drug_name: str
    risk_level: str
    affected_genes: list[dict[str, Any]]
    recommendations: str
    alternatives: list[AlternativeDrug] = []


class InteractionWarning(BaseModel):
    warning: str
    genes_involved: list[str]
    drugs_involved: list[str]
    severity: str  # MODERATE, HIGH


class MultiDrugAnalysisResponse(BaseModel):
    overall_risk: str
    per_drug_results: list[SingleDrugResult]
    interaction_warnings: list[InteractionWarning]
    summary: str
