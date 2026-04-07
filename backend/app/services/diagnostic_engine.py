"""
Diagnostic Engine — Orchestrates PGx analysis pipeline.

Coordinates the PGx analyzer and LLM service to produce complete
clinical decision support results.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crud_analysis import crud_analysis
from app.crud.crud_drug import crud_drug
from app.crud.crud_patient import crud_patient
from app.services.pgx_analyzer import analyze_interaction
from app.services.llm_service import generate_clinical_summary


async def run_analysis(
    db: AsyncSession, patient_id: str, drug_id: str
) -> dict:
    """
    Run a full PGx analysis for a patient-drug pair.

    1. Fetch patient and drug data
    2. Run PGx rule engine
    3. Generate clinical summary
    4. Store results
    """
    patient = await crud_patient.get(db, patient_id)
    if not patient:
        raise ValueError(f"Patient {patient_id} not found")

    drug = await crud_drug.get(db, drug_id)
    if not drug:
        raise ValueError(f"Drug {drug_id} not found")

    analysis = await crud_analysis.create(
        db,
        patient_id=patient.id,
        drug_id=drug.id,
        status="PENDING",
    )

    try:
        pgx_result = analyze_interaction(
            patient_genetic_profile=patient.genetic_profile or {},
            drug_pgx_info=drug.pgx_info or {},
        )

        patient_name = f"{patient.first_name} {patient.last_name}"
        llm_summary = generate_clinical_summary(
            patient_name=patient_name,
            drug_name=drug.name,
            drug_generic=drug.generic_name,
            risk_level=pgx_result["risk_level"],
            affected_genes=pgx_result["affected_genes"],
            recommendations=pgx_result["recommendations"],
        )

        analysis = await crud_analysis.update_result(
            db,
            analysis=analysis,
            risk_level=pgx_result["risk_level"],
            recommendations=pgx_result["recommendations"],
            affected_genes=pgx_result["affected_genes"],
            llm_summary=llm_summary,
        )

        # Re-fetch with relationships loaded
        analysis = await crud_analysis.get(db, str(analysis.id))

        return analysis

    except Exception as e:
        analysis.status = "FAILED"
        analysis.recommendations = f"Analysis failed: {str(e)}"
        db.add(analysis)
        await db.commit()
        raise
