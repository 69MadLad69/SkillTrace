from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m


class AnalysisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def enrolled_course_ids(self, student_id: UUID) -> list[UUID]:
        res = await self.session.execute(
            select(m.Enrollment.course_id).where(m.Enrollment.student_id == student_id))
        return list(res.scalars().all())

    async def course(self, course_id: UUID) -> m.Course | None:
        return (await self.session.execute(
            select(m.Course).where(m.Course.id == course_id))).scalar_one_or_none()

    async def topics(self, course_id: UUID) -> list[m.Topic]:
        res = await self.session.execute(
            select(m.Topic).where(m.Topic.course_id == course_id).order_by(m.Topic.order_index))
        return list(res.scalars().all())

    async def course_algorithm(self, course_id: UUID) -> str:
        res = await self.session.execute(
            select(m.CourseAlgorithm.algorithm).where(m.CourseAlgorithm.course_id == course_id))
        return res.scalar_one_or_none() or "bkt"

    async def materialized_mastery(self, student_id: UUID, skill_id: UUID, algo: str) -> float:
        res = await self.session.execute(
            select(m.StudentKnowledgeState.mastery_probability).where(
                m.StudentKnowledgeState.student_id == student_id,
                m.StudentKnowledgeState.skill_id == skill_id,
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return float(v) if v is not None else 0.0
