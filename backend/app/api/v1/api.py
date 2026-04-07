from fastapi import APIRouter

from app.api.v1.endpoints import auth, patients, drugs, analysis

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(drugs.router)
api_router.include_router(analysis.router)
