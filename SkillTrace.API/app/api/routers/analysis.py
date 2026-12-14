from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import analysis_service as asvc
from app.application.dto import KnowledgeAnalysisOut
from app.api.deps import current_user, get_session
from app.domain.entities import User
from app.infrastructure.repositories.analysis_repo import AnalysisRepository
from app.infrastructure.repositories.group_repo import ManageGroupRepository

router = APIRouter(tags=["analysis"])


def _svc(session: AsyncSession = Depends(get_session)) -> asvc.AnalysisService:
    return asvc.AnalysisService(AnalysisRepository(session), ManageGroupRepository(session))


@router.get("/me/knowledge", response_model=KnowledgeAnalysisOut)
async def my_knowledge(user: User = Depends(current_user), svc: asvc.AnalysisService = Depends(_svc)):
    return await svc.my_knowledge(user.id)


@router.get("/my/groups/{group_id}/members/{member_id}/knowledge", response_model=KnowledgeAnalysisOut)
async def member_knowledge(group_id: UUID, member_id: UUID, user: User = Depends(current_user),
                           svc: asvc.AnalysisService = Depends(_svc)):
    try:
        return await svc.member_knowledge(group_id, user.id, member_id)
    except asvc.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Не знайдено")
    except asvc.Forbidden:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Немає доступу")
