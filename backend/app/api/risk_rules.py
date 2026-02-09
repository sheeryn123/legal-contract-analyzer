from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_team_admin
from app.models.risk_rule import RiskRule
from app.models.user import User
from app.schemas.risk import RiskRuleCreate, RiskRuleResponse, RiskRuleUpdate
from app.core.audit import AuditActions, log_action

router = APIRouter()


@router.post("/", response_model=RiskRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_risk_rule(
    data: RiskRuleCreate,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    rule = RiskRule(
        name=data.name,
        description=data.description,
        clause_type=data.clause_type,
        pattern=data.pattern,
        keywords=data.keywords,
        risk_weight=data.risk_weight,
        severity=data.severity,
        is_active=data.is_active,
        team_id=current_user.team_id,
        created_by=current_user.id,
    )
    db.add(rule)
    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.RISK_RULE_CREATE, "risk_rule", rule.id,
        details={"name": rule.name, "severity": rule.severity},
        ip_address=request.client.host if request.client else None,
    )

    return RiskRuleResponse.model_validate(rule)


@router.get("/", response_model=List[RiskRuleResponse])
async def list_risk_rules(
    clause_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(RiskRule).where(
        (RiskRule.team_id == current_user.team_id) | (RiskRule.team_id.is_(None))
    )

    if clause_type:
        query = query.where(RiskRule.clause_type == clause_type)
    if is_active is not None:
        query = query.where(RiskRule.is_active == is_active)

    query = query.order_by(RiskRule.created_at.desc())
    result = await db.execute(query)
    rules = result.scalars().all()

    return [RiskRuleResponse.model_validate(r) for r in rules]


@router.get("/{rule_id}", response_model=RiskRuleResponse)
async def get_risk_rule(
    rule_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Risk rule not found")

    if rule.team_id and rule.team_id != current_user.team_id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Access denied")

    return RiskRuleResponse.model_validate(rule)


@router.put("/{rule_id}", response_model=RiskRuleResponse)
async def update_risk_rule(
    rule_id: int,
    data: RiskRuleUpdate,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Risk rule not found")

    if rule.team_id and rule.team_id != current_user.team_id:
        raise HTTPException(status_code=403, detail="Access denied")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rule, field, value)

    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.RISK_RULE_UPDATE, "risk_rule", rule.id,
        details=update_data,
        ip_address=request.client.host if request.client else None,
    )

    return RiskRuleResponse.model_validate(rule)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_risk_rule(
    rule_id: int,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Risk rule not found")

    if rule.team_id and rule.team_id != current_user.team_id:
        raise HTTPException(status_code=403, detail="Access denied")

    await db.delete(rule)
    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.RISK_RULE_DELETE, "risk_rule", rule_id,
        ip_address=request.client.host if request.client else None,
    )


@router.get("/defaults/list")
async def list_default_risk_indicators():
    from app.nlp.risk_scorer import RiskScorer
    scorer = RiskScorer()
    defaults = {}
    for clause_type, indicators in scorer.DEFAULT_RISK_INDICATORS.items():
        defaults[clause_type] = [
            {
                "name": ind.get("name", ""),
                "severity": ind.get("severity", "medium"),
                "weight": ind.get("weight", 1.0),
                "explanation": ind.get("explanation", ""),
            }
            for ind in indicators
        ]
    return defaults
