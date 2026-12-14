from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import ratings_service as rs
from app.application.dto import MyRatingOut, RatingBody, RatingSummaryOut
from app.api.deps import current_user, get_session, optional_user
from app.domain.entities import User
from app.infrastructure.repositories.ratings_repo import RatingsRepository

router = APIRouter(tags=["ratings"])


def _svc(session: AsyncSession = Depends(get_session)) -> rs.RatingsService:
    return rs.RatingsService(RatingsRepository(session))


@router.get("/courses/{course_id}/reviews", response_model=RatingSummaryOut)
async def reviews(course_id: UUID, user: User | None = Depends(optional_user),
                  svc: rs.RatingsService = Depends(_svc)):
    try:
        return await svc.summary(course_id, user.id if user else None)
    except rs.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Курс не знайдено")


@router.put("/courses/{course_id}/rating", response_model=MyRatingOut)
async def rate(course_id: UUID, body: RatingBody, user: User = Depends(current_user),
               svc: rs.RatingsService = Depends(_svc)):
    try:
        return await svc.rate(course_id, user.id, body.stars, body.comment)
    except rs.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Курс не знайдено")
