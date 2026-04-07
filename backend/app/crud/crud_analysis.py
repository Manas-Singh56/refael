import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.analysis import Analysis
from app.schemas.analysis import AnalysisRequest


class CRUDAnalysis:
    async def get(self, db: AsyncSession, analysis_id: str) -> Analysis | None:
        result = await db.execute(
            select(Analysis)
            .options(selectinload(Analysis.patient), selectinload(Analysis.drug))
            .where(Analysis.id == uuid.UUID(analysis_id))
        )
        return result.scalar_one_or_none()

    async def get_by_patient(
        self, db: AsyncSession, patient_id: str, skip: int = 0, limit: int = 50
    ) -> list[Analysis]:
        result = await db.execute(
            select(Analysis)
            .options(selectinload(Analysis.patient), selectinload(Analysis.drug))
            .where(Analysis.patient_id == uuid.UUID(patient_id))
            .order_by(Analysis.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_recent(
        self, db: AsyncSession, limit: int = 10
    ) -> list[Analysis]:
        result = await db.execute(
            select(Analysis)
            .options(selectinload(Analysis.patient), selectinload(Analysis.drug))
            .order_by(Analysis.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count(Analysis.id)))
        return result.scalar_one()

    async def count_by_risk(self, db: AsyncSession, risk_level: str) -> int:
        result = await db.execute(
            select(func.count(Analysis.id)).where(
                Analysis.risk_level == risk_level,
                Analysis.status == "COMPLETED",
            )
        )
        return result.scalar_one()

    async def create(self, db: AsyncSession, **kwargs) -> Analysis:
        db_obj = Analysis(**kwargs)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_result(
        self,
        db: AsyncSession,
        analysis: Analysis,
        risk_level: str,
        recommendations: str,
        affected_genes: list[dict],
        llm_summary: str,
    ) -> Analysis:
        analysis.status = "COMPLETED"
        analysis.risk_level = risk_level
        analysis.recommendations = recommendations
        analysis.affected_genes = affected_genes
        analysis.llm_summary = llm_summary
        db.add(analysis)
        await db.commit()
        await db.refresh(analysis)
        return analysis


crud_analysis = CRUDAnalysis()
