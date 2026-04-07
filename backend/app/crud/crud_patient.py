import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate


class CRUDPatient:
    async def get(self, db: AsyncSession, patient_id: str) -> Patient | None:
        result = await db.execute(
            select(Patient).where(Patient.id == uuid.UUID(patient_id))
        )
        return result.scalar_one_or_none()

    async def get_by_mrn(self, db: AsyncSession, mrn: str) -> Patient | None:
        result = await db.execute(
            select(Patient).where(Patient.medical_record_number == mrn)
        )
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
    ) -> list[Patient]:
        query = select(Patient)
        if search:
            search_filter = f"%{search.lower()}%"
            query = query.where(
                (func.lower(Patient.first_name).like(search_filter))
                | (func.lower(Patient.last_name).like(search_filter))
                | (func.lower(Patient.medical_record_number).like(search_filter))
            )
        query = query.order_by(Patient.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())

    async def count(
        self, db: AsyncSession, search: str | None = None
    ) -> int:
        query = select(func.count(Patient.id))
        if search:
            search_filter = f"%{search.lower()}%"
            query = query.where(
                (func.lower(Patient.first_name).like(search_filter))
                | (func.lower(Patient.last_name).like(search_filter))
                | (func.lower(Patient.medical_record_number).like(search_filter))
            )
        result = await db.execute(query)
        return result.scalar_one()

    async def create(self, db: AsyncSession, obj_in: PatientCreate) -> Patient:
        db_obj = Patient(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, db_obj: Patient, obj_in: PatientUpdate
    ) -> Patient:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, patient_id: str) -> bool:
        patient = await self.get(db, patient_id)
        if not patient:
            return False
        await db.delete(patient)
        await db.commit()
        return True


crud_patient = CRUDPatient()
