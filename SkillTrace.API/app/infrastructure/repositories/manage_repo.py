from __future__ import annotations

import secrets
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.infrastructure.db import models as m


class ManageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def owned(self, course_id: UUID, owner_id: UUID) -> m.Course | None:
        res = await self.session.execute(select(m.Course).where(m.Course.id == course_id))
        c = res.scalar_one_or_none()
        return c if (c and c.owner_id == owner_id) else None

    async def course(self, course_id: UUID) -> m.Course | None:
        return (await self.session.execute(select(m.Course).where(m.Course.id == course_id))).scalar_one_or_none()

    async def list_owned(self, owner_id: UUID) -> list[m.Course]:
        res = await self.session.execute(select(m.Course).where(m.Course.owner_id == owner_id))
        return list(res.scalars().all())

    async def topic_ids(self, course_id: UUID) -> list[UUID]:
        res = await self.session.execute(select(m.Topic.id).where(m.Topic.course_id == course_id))
        return list(res.scalars().all())

    async def lesson_count(self, course_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.ContentItem).join(m.Topic)
            .where(m.Topic.course_id == course_id, m.ContentItem.type == "lesson"))
        return int(res.scalar_one())

    async def student_count(self, course_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.Enrollment).where(m.Enrollment.course_id == course_id))
        return int(res.scalar_one())

    async def member_count(self, course: m.Course) -> int:
        if course.visibility == "private":
            res = await self.session.execute(
                select(func.count()).select_from(m.CourseMember).where(m.CourseMember.course_id == course.id))
            return int(res.scalar_one())
        return await self.student_count(course.id)

    async def rating_agg(self, course_id: UUID) -> tuple[float, int]:
        res = await self.session.execute(
            select(func.avg(m.CourseRating.stars), func.count())
            .select_from(m.CourseRating).where(m.CourseRating.course_id == course_id))
        avg, cnt = res.one()
        return (round(float(avg), 1) if avg is not None else 0.0), int(cnt or 0)

    async def algorithm(self, course_id: UUID) -> str:
        res = await self.session.execute(
            select(m.CourseAlgorithm.algorithm).where(m.CourseAlgorithm.course_id == course_id))
        return res.scalar_one_or_none() or "bkt"

    async def avg_mastery(self, course_id: UUID) -> int:
        algo = await self.algorithm(course_id)
        tids = await self.topic_ids(course_id)
        if not tids:
            return 0
        res = await self.session.execute(
            select(func.avg(m.StudentKnowledgeState.mastery_probability)).where(
                m.StudentKnowledgeState.skill_id.in_(tids),
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return round(float(v) * 100) if v is not None else 0

    async def update(self, course: m.Course, body) -> None:
        if body.title is not None: course.title = body.title
        if body.description is not None: course.description = body.description
        if body.category is not None: course.category = body.category
        if body.visibility in ("public", "private"):
            course.visibility = body.visibility
            if body.visibility == "public":
                await self._deactivate_invites(course.id)
        if body.isPublished is not None: course.is_published = body.isPublished
        if body.aiExplanations is not None: course.ai_explanations = body.aiExplanations
        if body.tags is not None:
            await self._set_tags(course, body.tags)
        await self.session.commit()

    async def delete(self, course: m.Course) -> None:
        await self.session.delete(course)
        await self.session.commit()

    async def _set_tags(self, course: m.Course, names: list[str]) -> None:
        course.tags.clear()
        for raw in names:
            name = raw.strip().lower()
            if not name:
                continue
            tag = (await self.session.execute(select(m.Tag).where(m.Tag.name == name))).scalar_one_or_none()
            if tag is None:
                tag = m.Tag(name=name)
                self.session.add(tag)
                await self.session.flush()
            course.tags.append(tag)

    async def invite_state(self, course_id: UUID):
        res = await self.session.execute(
            select(m.CourseInvitation).where(m.CourseInvitation.course_id == course_id,
                                             m.CourseInvitation.is_active.is_(True)))
        row = res.scalar_one_or_none()
        if row is None:
            return False, None
        return True, f"{settings.app_origin}/join/{row.token}"

    async def _deactivate_invites(self, course_id: UUID) -> None:
        for row in (await self.session.execute(
                select(m.CourseInvitation).where(m.CourseInvitation.course_id == course_id,
                                                 m.CourseInvitation.is_active.is_(True)))).scalars().all():
            row.is_active = False

    async def enable_invite(self, course_id: UUID) -> None:
        await self._deactivate_invites(course_id)
        self.session.add(m.CourseInvitation(course_id=course_id, token=secrets.token_hex(16), is_active=True))
        await self.session.commit()

    async def disable_invite(self, course_id: UUID) -> None:
        await self._deactivate_invites(course_id)
        await self.session.commit()

    async def get_content(self, course_id: UUID) -> list[dict]:
        res = await self.session.execute(
            select(m.Topic).where(m.Topic.course_id == course_id).order_by(m.Topic.order_index))
        out = []
        for t in res.scalars().all():
            items = []
            for it in t.items:
                items.append({
                    "id": str(it.id), "type": it.type, "title": it.title,
                    "content": it.content, "url": it.media_url, "filename": it.filename,
                    "questions": [{
                        "id": str(q.id), "type": q.type, "stem": q.stem, "answer": q.answer,
                        "options": [{"id": str(o.id), "text": o.text, "isCorrect": o.is_correct}
                                    for o in q.options],
                    } for q in it.questions],
                })
            out.append({"id": str(t.id), "title": t.title, "items": items})
        return out

    async def put_content(self, course_id: UUID, topics: list) -> None:
        await self.session.execute(delete(m.Topic).where(m.Topic.course_id == course_id))
        await self.session.flush()
        for ti, t in enumerate(topics):
            topic = m.Topic(course_id=course_id, title=t.title, order_index=ti)
            self.session.add(topic); await self.session.flush()
            for ii, it in enumerate(t.items):
                item = m.ContentItem(topic_id=topic.id, type=it.type, title=it.title,
                                     content=it.content, media_url=it.url, filename=it.filename,
                                     order_index=ii)
                self.session.add(item); await self.session.flush()
                if it.type == "quiz":
                    for qi, q in enumerate(it.questions):
                        question = m.Question(item_id=item.id, type=q.type, stem=q.stem,
                                              answer=q.answer, order_index=qi)
                        self.session.add(question); await self.session.flush()
                        for oi, o in enumerate(q.options):
                            self.session.add(m.QuestionOption(question_id=question.id, text=o.text,
                                                              is_correct=o.isCorrect, order_index=oi))
        await self.session.commit()

    async def search_tags(self, q: str) -> list[str]:
        rows = (await self.session.execute(select(m.Tag.name).order_by(m.Tag.name))).scalars().all()
        ql = q.strip().lower()
        return [t for t in rows if ql in t.lower()] if ql else list(rows)

    async def create_tag(self, name: str) -> str:
        name = name.strip().lower()
        existing = (await self.session.execute(select(m.Tag).where(m.Tag.name == name))).scalar_one_or_none()
        if existing is None:
            self.session.add(m.Tag(name=name))
            await self.session.commit()
        return name

    async def students(self, course_id: UUID):
        res = await self.session.execute(
            select(m.User).join(m.Enrollment, m.Enrollment.student_id == m.User.id)
            .where(m.Enrollment.course_id == course_id))
        return list(res.scalars().all())

    async def student_overall_mastery(self, course_id: UUID, student_id: UUID) -> int:
        algo = await self.algorithm(course_id)
        tids = await self.topic_ids(course_id)
        if not tids:
            return 0
        res = await self.session.execute(
            select(func.avg(m.StudentKnowledgeState.mastery_probability)).where(
                m.StudentKnowledgeState.student_id == student_id,
                m.StudentKnowledgeState.skill_id.in_(tids),
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return round(float(v) * 100) if v is not None else 0

    async def remove_student(self, course_id: UUID, student_id: UUID) -> None:
        await self.session.execute(delete(m.Enrollment).where(
            m.Enrollment.course_id == course_id, m.Enrollment.student_id == student_id))
        await self.session.commit()

    async def user_by_email(self, email: str) -> m.User | None:
        return (await self.session.execute(
            select(m.User).where(m.User.email == email.strip().lower()))).scalar_one_or_none()

    async def enroll_user(self, course_id: UUID, user_id: UUID) -> None:
        enr = (await self.session.execute(
            select(m.Enrollment).where(m.Enrollment.course_id == course_id,
                                       m.Enrollment.student_id == user_id))).scalar_one_or_none()
        if enr is None:
            self.session.add(m.Enrollment(student_id=user_id, course_id=course_id))
        mem = (await self.session.execute(
            select(m.CourseMember).where(m.CourseMember.course_id == course_id,
                                         m.CourseMember.user_id == user_id))).scalar_one_or_none()
        if mem is None:
            self.session.add(m.CourseMember(course_id=course_id, user_id=user_id))
        await self.session.commit()

    async def student_in_course(self, course_id: UUID, student_id: UUID) -> m.User | None:
        res = await self.session.execute(
            select(m.User).join(m.Enrollment, m.Enrollment.student_id == m.User.id)
            .where(m.Enrollment.course_id == course_id, m.User.id == student_id))
        return res.scalar_one_or_none()

    async def student_completed_by_type(self, course_id: UUID, student_id: UUID, item_type: str) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.ItemCompletion)
            .join(m.ContentItem, m.ContentItem.id == m.ItemCompletion.item_id)
            .join(m.Topic, m.Topic.id == m.ContentItem.topic_id)
            .where(m.Topic.course_id == course_id, m.ItemCompletion.student_id == student_id,
                   m.ContentItem.type == item_type))
        return int(res.scalar_one())

    async def student_topic_mastery_rows(self, course_id: UUID, student_id: UUID):
        algo = await self.algorithm(course_id)
        res = await self.session.execute(
            select(m.Topic).where(m.Topic.course_id == course_id).order_by(m.Topic.order_index))
        out = []
        for t in res.scalars().all():
            v = (await self.session.execute(
                select(m.StudentKnowledgeState.mastery_probability).where(
                    m.StudentKnowledgeState.student_id == student_id,
                    m.StudentKnowledgeState.skill_id == t.id,
                    m.StudentKnowledgeState.algorithm == algo))).scalar_one_or_none()
            out.append((t.title, round(float(v) * 100) if v is not None else 0))
        return out

    async def topic_mastery_rows(self, course_id: UUID):
        algo = await self.algorithm(course_id)
        res = await self.session.execute(
            select(m.Topic).where(m.Topic.course_id == course_id).order_by(m.Topic.order_index))
        out = []
        for t in res.scalars().all():
            vals = (await self.session.execute(
                select(m.StudentKnowledgeState.mastery_probability).where(
                    m.StudentKnowledgeState.skill_id == t.id,
                    m.StudentKnowledgeState.algorithm == algo))).scalars().all()
            if vals:
                avg = round(sum(float(v) for v in vals) / len(vals) * 100)
                struggling = sum(1 for v in vals if float(v) < 0.4)
            else:
                avg, struggling = 0, 0
            out.append((t.title, avg, struggling))
        return out
