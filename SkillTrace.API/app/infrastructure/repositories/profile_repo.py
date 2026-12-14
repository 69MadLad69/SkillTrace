from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m


class ProfileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def enrolled_count(self, student_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.Enrollment).where(m.Enrollment.student_id == student_id))
        return int(res.scalar_one())

    async def enrolled_courses(self, student_id: UUID) -> list[tuple[UUID, str]]:
        res = await self.session.execute(
            select(m.Course.id, m.CourseAlgorithm.algorithm)
            .join(m.Enrollment, m.Enrollment.course_id == m.Course.id)
            .outerjoin(m.CourseAlgorithm, m.CourseAlgorithm.course_id == m.Course.id)
            .where(m.Enrollment.student_id == student_id))
        return [(cid, algo or "bkt") for cid, algo in res.all()]

    async def course_topic_ids(self, course_id: UUID) -> list[UUID]:
        res = await self.session.execute(select(m.Topic.id).where(m.Topic.course_id == course_id))
        return list(res.scalars().all())

    async def avg_mastery(self, student_id: UUID, topic_ids: list[UUID], algo: str) -> float | None:
        if not topic_ids:
            return None
        res = await self.session.execute(
            select(func.avg(m.StudentKnowledgeState.mastery_probability)).where(
                m.StudentKnowledgeState.student_id == student_id,
                m.StudentKnowledgeState.skill_id.in_(topic_ids),
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return float(v) if v is not None else None

    async def completed_by_type(self, student_id: UUID, item_type: str) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.ItemCompletion)
            .join(m.ContentItem, m.ContentItem.id == m.ItemCompletion.item_id)
            .where(m.ItemCompletion.student_id == student_id, m.ContentItem.type == item_type))
        return int(res.scalar_one())

    async def active_days(self, student_id: UUID) -> int:
        days: set = set()
        comp = (await self.session.execute(
            select(m.ItemCompletion.completed_at).where(
                m.ItemCompletion.student_id == student_id))).scalars().all()
        att = (await self.session.execute(
            select(m.QuestionAttempt.created_at).where(
                m.QuestionAttempt.student_id == student_id))).scalars().all()
        for ts in list(comp) + list(att):
            if ts is not None:
                days.add(ts.date())
        return len(days)

    async def history(self, student_id: UUID) -> list[tuple]:
        res = await self.session.execute(
            select(m.ItemCompletion.id, m.ItemCompletion.item_id, m.ContentItem.type,
                   m.ContentItem.title, m.Course.title, m.ItemCompletion.completed_at)
            .join(m.ContentItem, m.ContentItem.id == m.ItemCompletion.item_id)
            .join(m.Topic, m.Topic.id == m.ContentItem.topic_id)
            .join(m.Course, m.Course.id == m.Topic.course_id)
            .where(m.ItemCompletion.student_id == student_id)
            .order_by(m.ItemCompletion.completed_at.desc()))
        return list(res.all())

    async def quiz_score(self, student_id: UUID, item_id: UUID) -> int | None:
        q_ids = (await self.session.execute(
            select(m.Question.id).where(m.Question.item_id == item_id))).scalars().all()
        if not q_ids:
            return None
        correct = 0
        answered = 0
        for qid in q_ids:
            res = await self.session.execute(
                select(m.QuestionAttempt.is_correct).where(
                    m.QuestionAttempt.student_id == student_id,
                    m.QuestionAttempt.question_id == qid)
                .order_by(m.QuestionAttempt.created_at.desc()).limit(1))
            last = res.scalar_one_or_none()
            if last is not None:
                answered += 1
                if last:
                    correct += 1
        if answered == 0:
            return None
        return round(correct / answered * 100)
