import re
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user, require_team_admin
from app.models.team import Team, TeamMember
from app.models.user import User
from app.schemas.team import (
    AddMemberRequest,
    TeamCreate,
    TeamDetailResponse,
    TeamMemberResponse,
    TeamResponse,
    TeamUpdate,
    UpdateMemberRoleRequest,
)
from app.core.audit import AuditActions, log_action
from app.core.exceptions import ForbiddenError, NotFoundError

router = APIRouter()


@router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(
    data: TeamCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    slug = re.sub(r"[^a-z0-9]+", "-", data.name.lower()).strip("-")
    existing = await db.execute(select(Team).where(Team.slug == slug))
    if existing.scalar_one_or_none():
        slug = f"{slug}-{current_user.id}"

    team = Team(name=data.name, slug=slug)
    db.add(team)
    await db.flush()

    membership = TeamMember(team_id=team.id, user_id=current_user.id, role="owner")
    db.add(membership)
    current_user.team_id = team.id
    current_user.role = "owner"
    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.TEAM_CREATE, "team", team.id,
        ip_address=request.client.host if request.client else None,
    )

    return TeamResponse(
        id=team.id, name=team.name, slug=team.slug,
        created_at=team.created_at, member_count=1,
    )


@router.get("/current", response_model=TeamDetailResponse)
async def get_current_team(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.team_id:
        raise HTTPException(status_code=404, detail="No team associated with your account")

    result = await db.execute(
        select(Team)
        .options(selectinload(Team.members).selectinload(TeamMember.user))
        .where(Team.id == current_user.team_id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise NotFoundError("Team")

    members = [
        TeamMemberResponse(
            id=m.id,
            user_id=m.user_id,
            email=m.user.email,
            full_name=m.user.full_name,
            role=m.role,
            joined_at=m.joined_at,
        )
        for m in team.members
    ]

    return TeamDetailResponse(
        id=team.id, name=team.name, slug=team.slug,
        created_at=team.created_at, member_count=len(members),
        members=members,
    )


@router.put("/current", response_model=TeamResponse)
async def update_team(
    data: TeamUpdate,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.team_id:
        raise HTTPException(status_code=404, detail="No team associated")

    result = await db.execute(
        select(Team).where(Team.id == current_user.team_id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise NotFoundError("Team")

    if data.name:
        team.name = data.name
    await db.flush()

    return TeamResponse(
        id=team.id, name=team.name, slug=team.slug,
        created_at=team.created_at,
    )


@router.post("/current/members", response_model=TeamMemberResponse)
async def add_member(
    data: AddMemberRequest,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.team_id:
        raise HTTPException(status_code=404, detail="No team associated")

    user_result = await db.execute(
        select(User).where(User.email == data.email)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise NotFoundError("User", detail=f"User with email {data.email} not found")

    existing = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == current_user.team_id,
            TeamMember.user_id == user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="User is already a member")

    membership = TeamMember(
        team_id=current_user.team_id,
        user_id=user.id,
        role=data.role,
    )
    db.add(membership)
    user.team_id = current_user.team_id
    user.role = data.role
    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.TEAM_MEMBER_ADD, "team_member", membership.id,
        details={"email": data.email, "role": data.role},
        ip_address=request.client.host if request.client else None,
    )

    return TeamMemberResponse(
        id=membership.id,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=membership.role,
        joined_at=membership.joined_at,
    )


@router.put("/current/members/{member_id}/role")
async def update_member_role(
    member_id: int,
    data: UpdateMemberRoleRequest,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.id == member_id,
            TeamMember.team_id == current_user.team_id,
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise NotFoundError("Team member")

    if membership.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot change your own role")

    membership.role = data.role
    await db.flush()

    user_result = await db.execute(select(User).where(User.id == membership.user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.role = data.role
        await db.flush()

    await log_action(
        db, current_user.id, AuditActions.TEAM_MEMBER_ROLE_CHANGE, "team_member",
        member_id, details={"new_role": data.role},
        ip_address=request.client.host if request.client else None,
    )

    return {"message": "Role updated successfully"}


@router.delete("/current/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    member_id: int,
    request: Request,
    current_user: User = Depends(require_team_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.id == member_id,
            TeamMember.team_id == current_user.team_id,
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise NotFoundError("Team member")

    if membership.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot remove yourself from the team")

    user_result = await db.execute(select(User).where(User.id == membership.user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.team_id = None
        user.role = "member"

    await db.delete(membership)
    await db.flush()

    await log_action(
        db, current_user.id, AuditActions.TEAM_MEMBER_REMOVE, "team_member",
        member_id,
        ip_address=request.client.host if request.client else None,
    )
