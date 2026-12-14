from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.profile_service import ProfileService
from app.application.dto import HistoryItemOut, UserStatsOut
from app.api.deps import current_user, get_session
from app.domain.entities import User
from app.infrastructure.repositories.profile_repo import ProfileRepository
from app.infrastructure.repositories.user_repo import SqlUserRepository

router = APIRouter(tags=["profile"])


def _svc(session: AsyncSession = Depends(get_session)) -> ProfileService:
    return ProfileService(ProfileRepository(session), SqlUserRepository(session))


@router.get("/me/stats", response_model=UserStatsOut)
async def my_stats(user: User = Depends(current_user), svc: ProfileService = Depends(_svc)):
    return await svc.stats(user)


@router.get("/me/history", response_model=list[HistoryItemOut])
async def my_history(user: User = Depends(current_user), svc: ProfileService = Depends(_svc)):
    return await svc.history(user)
