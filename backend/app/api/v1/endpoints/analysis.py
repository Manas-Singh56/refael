from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.crud.crud_analysis import crud_analysis
from app.crud.crud_drug import crud_drug
from app.crud.crud_patient import crud_patient
from app.db.session import get_db
from app.models.user import User
from app.schemas.analysis import (
    AnalysisRequest,
    AnalysisListResponse,
    AnalysisResponse,
    QuickCheckRequest,
    QuickCheckResponse,
    MultiDrugAnalysisRequest,
    MultiDrugQuickCheckRequest,
    MultiDrugAnalysisResponse,
    AlternativeDrug,
    SingleDrugResult,
    InteractionWarning,
)
from app.services.diagnostic_engine import run_analysis
from app.services.pgx_analyzer import (
    analyze_interaction,
    find_alternatives,
    analyze_multi_drug_interactions,
)
from app.services.llm_service import generate_clinical_summary

router = APIRouter(prefix="/analysis", tags=["Analysis"])


def _format_analysis(a) -> AnalysisResponse:
    patient_name = None
    drug_name = None
    if a.patient:
        patient_name = f"{a.patient.first_name} {a.patient.last_name}"
    if a.drug:
        drug_name = a.drug.name
    return AnalysisResponse(
        id=str(a.id),
        patient_id=str(a.patient_id),
        drug_id=str(a.drug_id),
        status=a.status,
        risk_level=a.risk_level,
        recommendations=a.recommendations,
        affected_genes=a.affected_genes,
        llm_summary=a.llm_summary,
        created_at=a.created_at,
        patient_name=patient_name,
        drug_name=drug_name,
    )


@router.post("", response_model=AnalysisResponse, status_code=201)
async def create_analysis(
    body: AnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        analysis = await run_analysis(db, body.patient_id, body.drug_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return _format_analysis(analysis)


@router.post("/quick-check", response_model=QuickCheckResponse)
async def quick_check(
    body: QuickCheckRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Consumer-friendly drug check — no patient record needed.
    Accepts genetic profile + drug_id, returns risk + alternatives.
    """
    drug = await crud_drug.get(db, body.drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")

    pgx_result = analyze_interaction(
        patient_genetic_profile=body.genetic_profile,
        drug_pgx_info=drug.pgx_info or {},
    )

    summary = generate_clinical_summary(
        patient_name="Patient",
        drug_name=drug.name,
        drug_generic=drug.generic_name,
        risk_level=pgx_result["risk_level"],
        affected_genes=pgx_result["affected_genes"],
        recommendations=pgx_result["recommendations"],
    )

    # Find alternatives if risk >= MODERATE
    alternatives = []
    if pgx_result["risk_level"] in ("MODERATE", "HIGH", "CONTRAINDICATED"):
        all_drugs = await crud_drug.get_multi(db, skip=0, limit=500)
        alt_list = find_alternatives(
            target_drug_class=drug.drug_class,
            patient_genetic_profile=body.genetic_profile,
            all_drugs=all_drugs,
            exclude_drug_id=str(drug.id),
        )
        alternatives = [AlternativeDrug(**a) for a in alt_list]

    return QuickCheckResponse(
        drug_id=str(drug.id),
        drug_name=drug.name,
        risk_level=pgx_result["risk_level"],
        affected_genes=pgx_result["affected_genes"],
        recommendations=pgx_result["recommendations"],
        summary=summary,
        alternatives=alternatives,
    )


@router.post("/multi", response_model=MultiDrugAnalysisResponse)
async def multi_drug_analysis(
    body: MultiDrugAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze multiple drugs against a patient's genetic profile."""
    patient = await crud_patient.get(db, body.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    drugs = []
    for drug_id in body.drug_ids:
        drug = await crud_drug.get(db, drug_id)
        if not drug:
            raise HTTPException(status_code=404, detail=f"Drug {drug_id} not found")
        drugs.append(drug)

    result = analyze_multi_drug_interactions(
        patient_genetic_profile=patient.genetic_profile or {},
        drugs=drugs,
    )

    # Find alternatives for high-risk drugs
    all_drugs = await crud_drug.get_multi(db, skip=0, limit=500)
    per_drug_results = []
    for dr in result["per_drug_results"]:
        alts = []
        if dr["risk_level"] in ("MODERATE", "HIGH", "CONTRAINDICATED"):
            drug_obj = next(d for d in drugs if str(d.id) == dr["drug_id"])
            alt_list = find_alternatives(
                target_drug_class=drug_obj.drug_class,
                patient_genetic_profile=patient.genetic_profile or {},
                all_drugs=all_drugs,
                exclude_drug_id=dr["drug_id"],
            )
            alts = [AlternativeDrug(**a) for a in alt_list]
        per_drug_results.append(SingleDrugResult(**dr, alternatives=alts))

    warnings = [InteractionWarning(**w) for w in result["interaction_warnings"]]

    # Generate combined summary
    drug_names = [d.name for d in drugs]
    summary_parts = [
        f"## Multi-Drug PGx Analysis",
        f"**Drugs analyzed:** {', '.join(drug_names)}",
        f"**Overall risk:** {result['overall_risk']}",
        "",
    ]
    if warnings:
        summary_parts.append("### ⚠️ Drug Interaction Warnings")
        for w in warnings:
            summary_parts.append(f"- {w.warning}")
        summary_parts.append("")

    summary_parts.append(
        "*This analysis considers enzyme competition. "
        "Clinical judgement should always be applied.*"
    )

    return MultiDrugAnalysisResponse(
        overall_risk=result["overall_risk"],
        per_drug_results=per_drug_results,
        interaction_warnings=warnings,
        summary="\n".join(summary_parts),
    )


@router.post("/multi-check", response_model=MultiDrugAnalysisResponse)
async def multi_drug_quick_check(
    body: MultiDrugQuickCheckRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Multi-drug check without patient record (consumer mode)."""
    drugs = []
    for drug_id in body.drug_ids:
        drug = await crud_drug.get(db, drug_id)
        if not drug:
            raise HTTPException(status_code=404, detail=f"Drug {drug_id} not found")
        drugs.append(drug)

    result = analyze_multi_drug_interactions(
        patient_genetic_profile=body.genetic_profile,
        drugs=drugs,
    )

    all_drugs = await crud_drug.get_multi(db, skip=0, limit=500)
    per_drug_results = []
    for dr in result["per_drug_results"]:
        alts = []
        if dr["risk_level"] in ("MODERATE", "HIGH", "CONTRAINDICATED"):
            drug_obj = next(d for d in drugs if str(d.id) == dr["drug_id"])
            alt_list = find_alternatives(
                target_drug_class=drug_obj.drug_class,
                patient_genetic_profile=body.genetic_profile,
                all_drugs=all_drugs,
                exclude_drug_id=dr["drug_id"],
            )
            alts = [AlternativeDrug(**a) for a in alt_list]
        per_drug_results.append(SingleDrugResult(**dr, alternatives=alts))

    warnings = [InteractionWarning(**w) for w in result["interaction_warnings"]]

    drug_names = [d.name for d in drugs]
    summary_parts = [
        f"## Multi-Drug PGx Analysis",
        f"**Drugs analyzed:** {', '.join(drug_names)}",
        f"**Overall risk:** {result['overall_risk']}",
        "",
    ]
    if warnings:
        summary_parts.append("### ⚠️ Drug Interaction Warnings")
        for w in warnings:
            summary_parts.append(f"- {w.warning}")
        summary_parts.append("")

    return MultiDrugAnalysisResponse(
        overall_risk=result["overall_risk"],
        per_drug_results=per_drug_results,
        interaction_warnings=warnings,
        summary="\n".join(summary_parts),
    )


@router.get("/recent", response_model=AnalysisListResponse)
async def get_recent_analyses(
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analyses = await crud_analysis.get_recent(db, limit=limit)
    return AnalysisListResponse(
        analyses=[_format_analysis(a) for a in analyses],
        total=len(analyses),
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analysis = await crud_analysis.get(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return _format_analysis(analysis)


@router.get("/patient/{patient_id}", response_model=AnalysisListResponse)
async def get_patient_analyses(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analyses = await crud_analysis.get_by_patient(db, patient_id)
    return AnalysisListResponse(
        analyses=[_format_analysis(a) for a in analyses],
        total=len(analyses),
    )
