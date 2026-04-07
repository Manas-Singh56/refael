import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.drug import Drug
from app.schemas.drug import DrugCreate, DrugUpdate


class CRUDDrug:
    async def get(self, db: AsyncSession, drug_id: str) -> Drug | None:
        result = await db.execute(
            select(Drug).where(Drug.id == uuid.UUID(drug_id))
        )
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
    ) -> list[Drug]:
        query = select(Drug)
        if search:
            search_filter = f"%{search.lower()}%"
            query = query.where(
                (func.lower(Drug.name).like(search_filter))
                | (func.lower(Drug.generic_name).like(search_filter))
                | (func.lower(Drug.drug_class).like(search_filter))
            )
        query = query.order_by(Drug.name).offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())

    async def count(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count(Drug.id)))
        return result.scalar_one()

    async def create(self, db: AsyncSession, obj_in: DrugCreate) -> Drug:
        db_obj = Drug(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, db_obj: Drug, obj_in: DrugUpdate
    ) -> Drug:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


crud_drug = CRUDDrug()
