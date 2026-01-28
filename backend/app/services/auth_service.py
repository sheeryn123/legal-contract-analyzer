import re
from typing import Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.models.team import Team, TeamMember
from app.models.user import User


class AuthService:

    @staticmethod
    async def register_user(
        db: AsyncSession,
        email: str,
        password: str,
        full_name: str,
        team_name: Optional[str] = None,
    ) -> Tuple[User, dict]:
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")

        hashed = hash_password(password)
        user = User(
            email=email,
            hashed_password=hashed,
            full_name=full_name,
            role="owner" if team_name else "member",
        )
        db.add(user)
        await db.flush()

        if team_name:
            slug = re.sub(r"[^a-z0-9]+", "-", team_name.lower()).strip("-")
            existing_team = await db.execute(select(Team).where(Team.slug == slug))
            if existing_team.scalar_one_or_none():
                slug = f"{slug}-{user.id}"

            team = Team(name=team_name, slug=slug)
            db.add(team)
            await db.flush()

            user.team_id = team.id
            membership = TeamMember(team_id=team.id, user_id=user.id, role="owner")
            db.add(membership)

        await db.flush()

        tokens = AuthService._generate_tokens(user)
        return user, tokens

    @staticmethod
    async def login(
        db: AsyncSession, email: str, password: str
    ) -> Tuple[User, dict]:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid email or password")

        if not user.is_active:
            raise ValueError("Account is inactive")

        tokens = AuthService._generate_tokens(user)
        return user, tokens

    @staticmethod
    async def refresh_token(db: AsyncSession, refresh_token: str) -> dict:
        payload = decode_refresh_token(refresh_token)
        if not payload:
            raise ValueError("Invalid or expired refresh token")

        user_id = payload.get("sub")
        result = await db.execute(select(User).where(User.id == int(user_id)))
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            raise ValueError("User not found or inactive")

        return AuthService._generate_tokens(user)

    @staticmethod
    async def change_password(
        db: AsyncSession,
        user: User,
        current_password: str,
        new_password: str,
    ) -> bool:
        if not verify_password(current_password, user.hashed_password):
            raise ValueError("Current password is incorrect")

        user.hashed_password = hash_password(new_password)
        await db.flush()
        return True

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_user(
        db: AsyncSession,
        user: User,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
    ) -> User:
        if email and email != user.email:
            existing = await db.execute(select(User).where(User.email == email))
            if existing.scalar_one_or_none():
                raise ValueError("Email already in use")
            user.email = email

        if full_name:
            user.full_name = full_name

        await db.flush()
        return user

    @staticmethod
    def _generate_tokens(user: User) -> dict:
        token_data = {"sub": str(user.id), "email": user.email}
        access_token = create_access_token(token_data)
        refresh = create_refresh_token(token_data)
        return {
            "access_token": access_token,
            "refresh_token": refresh,
            "token_type": "bearer",
        }
