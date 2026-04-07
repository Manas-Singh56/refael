from datetime import datetime
from typing import Any

from pydantic import BaseModel


class DrugCreate(BaseModel):
    name: str
    generic_name: str
    drug_class: str
    description: str = ""
    pgx_info: dict[str, Any] = {}


class DrugUpdate(BaseModel):
    name: str | None = None
    generic_name: str | None = None
    drug_class: str | None = None
    description: str | None = None
    pgx_info: dict[str, Any] | None = None


class DrugResponse(BaseModel):
    id: str
    name: str
    generic_name: str
    drug_class: str
    description: str
    pgx_info: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class DrugListResponse(BaseModel):
    drugs: list[DrugResponse]
    total: int
