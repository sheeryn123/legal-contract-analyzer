from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)


class TeamMemberResponse(BaseModel):
    id: int
    user_id: int
    email: str
    full_name: str
    role: str
    joined_at: datetime

    model_config = {"from_attributes": True}


class TeamResponse(TeamBase):
    id: int
    slug: str
    created_at: datetime
    member_count: Optional[int] = 0

    model_config = {"from_attributes": True}


class TeamDetailResponse(TeamResponse):
    members: List[TeamMemberResponse] = []


class AddMemberRequest(BaseModel):
    email: str
    role: str = "member"


class UpdateMemberRoleRequest(BaseModel):
    role: str = Field(..., pattern="^(member|admin|viewer)$")
