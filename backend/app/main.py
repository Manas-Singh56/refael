import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import async_session_factory, engine
from app.db.seed import seed_database

# Ensure all models are imported so Base.metadata sees them
import app.models  # noqa: F401

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and seed data
    logger.info("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Tables created.")

    async with async_session_factory() as session:
        await seed_database(session)

    yield

    # Shutdown
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Pharmacogenomics Clinical Decision Support Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}


@app.get("/api/v1/stats")
async def get_stats():
    """Dashboard stats endpoint."""
    from sqlalchemy import func, select
    from app.models.patient import Patient
    from app.models.drug import Drug
    from app.models.analysis import Analysis

    async with async_session_factory() as db:
        patients = (await db.execute(select(func.count(Patient.id)))).scalar_one()
        drugs = (await db.execute(select(func.count(Drug.id)))).scalar_one()
        analyses = (await db.execute(select(func.count(Analysis.id)))).scalar_one()
        high_risk = (
            await db.execute(
                select(func.count(Analysis.id)).where(
                    Analysis.risk_level.in_(["HIGH", "CONTRAINDICATED"]),
                    Analysis.status == "COMPLETED",
                )
            )
        ).scalar_one()

    return {
        "total_patients": patients,
        "total_drugs": drugs,
        "total_analyses": analyses,
        "high_risk_count": high_risk,
    }
