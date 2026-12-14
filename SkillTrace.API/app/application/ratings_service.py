from __future__ import annotations

from uuid import UUID

from app.application.dto import MyRatingOut, RatingSummaryOut, ReviewOut
from app.infrastructure.repositories.ratings_repo import RatingsRepository


class NotFound(Exception): ...


def _my(row) -> MyRatingOut:
    return MyRatingOut(stars=row.stars, comment=row.comment,
                       progressAtReview=row.progress_at_review,
                       updatedAt=row.updated_at.isoformat() if row.updated_at else "")


class RatingsService:
    def __init__(self, repo: RatingsRepository):
        self.repo = repo

    async def summary(self, course_id: UUID, user_id: UUID | None) -> RatingSummaryOut:
        if not await self.repo.course_exists(course_id):
            raise NotFound()
        avg, cnt = await self.repo.summary(course_id)
        reviews = [ReviewOut(
            id=str(r.id), authorName=r.user.full_name if r.user else "—",
            stars=r.stars, comment=r.comment, progressAtReview=r.progress_at_review,
            createdAt=r.created_at.isoformat() if r.created_at else "")
            for r in await self.repo.reviews(course_id)]
        mine = None
        if user_id is not None:
            row = await self.repo.my_rating(course_id, user_id)
            mine = _my(row) if row else None
        return RatingSummaryOut(average=avg, count=cnt, myRating=mine, reviews=reviews)

    async def rate(self, course_id: UUID, user_id: UUID, stars: int, comment: str) -> MyRatingOut:
        if not await self.repo.course_exists(course_id):
            raise NotFound()
        progress = await self.repo.course_progress(user_id, course_id)
        row = await self.repo.upsert(course_id, user_id, stars, comment.strip(), progress)
        return _my(row)
