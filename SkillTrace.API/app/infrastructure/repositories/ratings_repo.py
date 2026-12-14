from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m


class RatingsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def course_exists(self, course_id: UUID) -> bool:
        return (await self.session.execute(
            select(m.Course.id).where(m.Course.id == course_id))).scalar_one_or_none() is not None

    async def summary(self, course_id: UUID) -> tuple[float, int]:
        res = await self.session.execute(
            select(func.avg(m.CourseRating.stars), func.count())
            .select_from(m.CourseRating).where(m.CourseRating.course_id == course_id))
        avg, cnt = res.one()
        return (round(float(avg), 1) if avg is not None else 0.0), int(cnt or 0)

    async def reviews(self, course_id: UUID) -> list[m.CourseRating]:
        res = await self.session.execute(
            select(m.CourseRating).where(m.CourseRating.course_id == course_id,
                                         m.CourseRating.comment != "")
            .order_by(m.CourseRating.updated_at.desc()))
        return list(res.scalars().all())

    async def my_rating(self, course_id: UUID, user_id: UUID) -> m.CourseRating | None:
        res = await self.session.execute(
            select(m.CourseRating).where(m.CourseRating.course_id == course_id,
                                         m.CourseRating.user_id == user_id))
        return res.scalar_one_or_none()

    async def course_progress(self, user_id: UUID, course_id: UUID) -> int:
        item_ids = (await self.session.execute(
            select(m.ContentItem.id).join(m.Topic).where(m.Topic.course_id == course_id))).scalars().all()
        total = len(item_ids)
        if total == 0:
            return 0
        done = int((await self.session.execute(
            select(func.count()).select_from(m.ItemCompletion).where(
                m.ItemCompletion.student_id == user_id,
                m.ItemCompletion.item_id.in_(item_ids)))).scalar_one())
        return round(done / total * 100)

    async def upsert(self, course_id: UUID, user_id: UUID, stars: int, comment: str,
                     progress: int) -> m.CourseRating:
        row = await self.my_rating(course_id, user_id)
        if row is None:
            row = m.CourseRating(course_id=course_id, user_id=user_id, stars=stars,
                                 comment=comment, progress_at_review=progress)
            self.session.add(row)
        else:
            row.stars = stars
            row.comment = comment
            row.progress_at_review = progress
        await self.session.commit()
        await self.session.refresh(row)
        return row
