from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m


class LearningRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def topics(self, course_id: UUID) -> list[m.Topic]:
        res = await self.session.execute(
            select(m.Topic).where(m.Topic.course_id == course_id).order_by(m.Topic.order_index))
        return list(res.scalars().all())

    async def flat_items(self, course_id: UUID) -> list[tuple[UUID, str, str, UUID, str]]:
        out = []
        for t in await self.topics(course_id):
            for it in t.items:
                kind = "quiz" if it.type == "quiz" else "lesson"
                out.append((it.id, kind, it.title, t.id, t.title))
        return out

    async def completed_ids(self, student_id: UUID, course_id: UUID) -> set[UUID]:
        item_ids = [iid for iid, *_ in await self.flat_items(course_id)]
        if not item_ids:
            return set()
        res = await self.session.execute(
            select(m.ItemCompletion.item_id).where(
                m.ItemCompletion.student_id == student_id,
                m.ItemCompletion.item_id.in_(item_ids)))
        return set(res.scalars().all())

    async def get_item(self, item_id: UUID) -> m.ContentItem | None:
        res = await self.session.execute(select(m.ContentItem).where(m.ContentItem.id == item_id))
        return res.scalar_one_or_none()

    async def topic_title(self, topic_id: UUID) -> str:
        res = await self.session.execute(select(m.Topic.title).where(m.Topic.id == topic_id))
        return res.scalar_one_or_none() or ""

    async def is_completed(self, student_id: UUID, item_id: UUID) -> bool:
        res = await self.session.execute(
            select(m.ItemCompletion).where(m.ItemCompletion.student_id == student_id,
                                           m.ItemCompletion.item_id == item_id))
        return res.scalar_one_or_none() is not None

    async def mark_complete(self, student_id: UUID, item_id: UUID) -> None:
        if not await self.is_completed(student_id, item_id):
            self.session.add(m.ItemCompletion(student_id=student_id, item_id=item_id))
            await self.session.commit()

    async def add_attempt(self, student_id, question_id, skill_id, correct) -> None:
        self.session.add(m.QuestionAttempt(student_id=student_id, question_id=question_id,
                                           skill_id=skill_id, is_correct=bool(correct)))
        await self.session.commit()

    async def enrolled_course_ids(self, student_id: UUID) -> list[UUID]:
        res = await self.session.execute(
            select(m.Enrollment.course_id).where(m.Enrollment.student_id == student_id))
        return list(res.scalars().all())

    async def materialized_mastery(self, student_id: UUID, skill_id: UUID, algo: str) -> float:
        res = await self.session.execute(
            select(m.StudentKnowledgeState.mastery_probability).where(
                m.StudentKnowledgeState.student_id == student_id,
                m.StudentKnowledgeState.skill_id == skill_id,
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return float(v) if v is not None else 0.0

    async def course_ai_explanations(self, course_id: UUID) -> bool:
        res = await self.session.execute(
            select(m.Course.ai_explanations).where(m.Course.id == course_id))
        return bool(res.scalar_one_or_none())

    async def course_algorithm(self, course_id: UUID) -> str:
        res = await self.session.execute(
            select(m.CourseAlgorithm.algorithm).where(m.CourseAlgorithm.course_id == course_id))
        return res.scalar_one_or_none() or "bkt"

    async def set_course_algorithm(self, course_id: UUID, algo: str) -> None:
        res = await self.session.execute(
            select(m.CourseAlgorithm).where(m.CourseAlgorithm.course_id == course_id))
        row = res.scalar_one_or_none()
        if row is None:
            self.session.add(m.CourseAlgorithm(course_id=course_id, algorithm=algo))
        else:
            row.algorithm = algo
        await self.session.commit()
