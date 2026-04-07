from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.crud.crud_drug import crud_drug
from app.db.session import get_db
from app.models.drug import Drug
from app.models.gene import Gene
from app.models.user import User
from app.schemas.drug import DrugCreate, DrugListResponse, DrugResponse

router = APIRouter(prefix="/drugs", tags=["Drugs"])


@router.get("", response_model=DrugListResponse)
async def list_drugs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    drugs = await crud_drug.get_multi(db, skip=skip, limit=limit, search=search)
    total = await crud_drug.count(db)
    return DrugListResponse(
        drugs=[
            DrugResponse(
                id=str(d.id),
                name=d.name,
                generic_name=d.generic_name,
                drug_class=d.drug_class,
                description=d.description,
                pgx_info=d.pgx_info or {},
                created_at=d.created_at,
            )
            for d in drugs
        ],
        total=total,
    )


@router.get("/gene-interactions")
async def get_gene_drug_interactions(
    gene: str | None = Query(None, description="Filter by gene symbol, e.g. CYP2D6"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return all gene-drug interaction data.

    Each entry shows a drug, the related gene, and the per-phenotype
    risk levels / recommendations extracted from pgx_info.
    Optionally filter to a single gene.
    """
    drugs = await crud_drug.get_multi(db, skip=0, limit=500)

    # Build gene metadata lookup
    gene_rows = (await db.execute(select(Gene))).scalars().all()
    gene_meta = {g.symbol: g for g in gene_rows}

    interactions = []
    for drug in drugs:
        if not drug.pgx_info:
            continue
        for gene_symbol, phenotype_map in drug.pgx_info.items():
            if gene and gene.upper() != gene_symbol.upper():
                continue
            gm = gene_meta.get(gene_symbol)
            interactions.append(
                {
                    "drug_id": str(drug.id),
                    "drug_name": drug.name,
                    "drug_class": drug.drug_class,
                    "gene": gene_symbol,
                    "gene_name": gm.name if gm else None,
                    "chromosome": gm.chromosome if gm else None,
                    "phenotypes": phenotype_map,
                }
            )

    return {"interactions": interactions, "total": len(interactions)}


@router.get("/{drug_id}", response_model=DrugResponse)
async def get_drug(
    drug_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    drug = await crud_drug.get(db, drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    return DrugResponse(
        id=str(drug.id),
        name=drug.name,
        generic_name=drug.generic_name,
        drug_class=drug.drug_class,
        description=drug.description,
        pgx_info=drug.pgx_info or {},
        created_at=drug.created_at,
    )


@router.get("/{drug_id}/interactions")
async def get_drug_interactions(
    drug_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return gene interaction data for a specific drug."""
    drug = await crud_drug.get(db, drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")

    gene_rows = (await db.execute(select(Gene))).scalars().all()
    gene_meta = {g.symbol: g for g in gene_rows}

    interactions = []
    for gene_symbol, phenotype_map in (drug.pgx_info or {}).items():
        gm = gene_meta.get(gene_symbol)
        interactions.append(
            {
                "gene": gene_symbol,
                "gene_name": gm.name if gm else None,
                "chromosome": gm.chromosome if gm else None,
                "phenotypes": phenotype_map,
            }
        )

    return {
        "drug_id": str(drug.id),
        "drug_name": drug.name,
        "drug_class": drug.drug_class,
        "interactions": interactions,
    }


@router.post("", response_model=DrugResponse, status_code=201)
async def create_drug(
    body: DrugCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    drug = await crud_drug.create(db, obj_in=body)
    return DrugResponse(
        id=str(drug.id),
        name=drug.name,
        generic_name=drug.generic_name,
        drug_class=drug.drug_class,
        description=drug.description,
        pgx_info=drug.pgx_info or {},
        created_at=drug.created_at,
    )
