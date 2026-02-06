from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.clause import Clause, Entity
from app.models.contract import Contract
from app.models.user import User
from app.schemas.clause import ClauseResponse, ClauseTypeCount, EntityResponse

router = APIRouter()


@router.get("/contract/{contract_id}", response_model=List[ClauseResponse])
async def get_contract_clauses(
    contract_id: int,
    clause_type: Optional[str] = None,
    min_risk_score: Optional[float] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract_result = await db.execute(
        select(Contract).where(Contract.id == contract_id)
    )
    contract = contract_result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if not current_user.is_superuser and contract.team_id != current_user.team_id:
        if contract.uploaded_by != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")

    query = (
        select(Clause)
        .where(Clause.contract_id == contract_id)
        .order_by(Clause.start_char.asc())
    )

    if clause_type:
        query = query.where(Clause.clause_type == clause_type)

    if min_risk_score is not None:
        query = query.where(Clause.risk_score >= min_risk_score)

    result = await db.execute(query)
    clauses = result.scalars().all()

    return [ClauseResponse.model_validate(c) for c in clauses]


@router.get("/contract/{contract_id}/entities", response_model=List[EntityResponse])
async def get_contract_entities(
    contract_id: int,
    entity_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract_result = await db.execute(
        select(Contract).where(Contract.id == contract_id)
    )
    contract = contract_result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if not current_user.is_superuser and contract.team_id != current_user.team_id:
        if contract.uploaded_by != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")

    query = (
        select(Entity)
        .where(Entity.contract_id == contract_id)
        .order_by(Entity.start_char.asc())
    )

    if entity_type:
        query = query.where(Entity.entity_type == entity_type)

    result = await db.execute(query)
    entities = result.scalars().all()

    return [EntityResponse.model_validate(e) for e in entities]


@router.get("/contract/{contract_id}/types", response_model=List[ClauseTypeCount])
async def get_clause_type_distribution(
    contract_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract_result = await db.execute(
        select(Contract).where(Contract.id == contract_id)
    )
    contract = contract_result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    result = await db.execute(
        select(
            Clause.clause_type,
            func.count(Clause.id).label("count"),
            func.avg(Clause.risk_score).label("avg_risk_score"),
        )
        .where(Clause.contract_id == contract_id)
        .group_by(Clause.clause_type)
        .order_by(func.count(Clause.id).desc())
    )

    return [
        ClauseTypeCount(
            clause_type=row[0],
            count=row[1],
            avg_risk_score=round(row[2], 2) if row[2] else None,
        )
        for row in result.all()
    ]


@router.get("/{clause_id}", response_model=ClauseResponse)
async def get_clause(
    clause_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Clause).where(Clause.id == clause_id))
    clause = result.scalar_one_or_none()
    if not clause:
        raise HTTPException(status_code=404, detail="Clause not found")

    return ClauseResponse.model_validate(clause)
