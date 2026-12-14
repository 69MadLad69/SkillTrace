from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m


class ManageGroupRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, group_id: UUID) -> m.Group | None:
        return (await self.session.execute(
            select(m.Group).where(m.Group.id == group_id))).scalar_one_or_none()

    async def list_owned(self, owner_id: UUID) -> list[m.Group]:
        res = await self.session.execute(
            select(m.Group).where(m.Group.owner_id == owner_id).order_by(m.Group.created_at))
        return list(res.scalars().all())

    async def list_joined(self, user_id: UUID) -> list[m.Group]:
        res = await self.session.execute(
            select(m.Group).join(m.GroupMember, m.GroupMember.group_id == m.Group.id)
            .where(m.GroupMember.user_id == user_id).order_by(m.Group.created_at))
        return list(res.scalars().all())

    async def create(self, owner_id: UUID, name: str, description: str) -> m.Group:
        g = m.Group(owner_id=owner_id, name=name, description=description or "")
        self.session.add(g)
        await self.session.commit()
        await self.session.refresh(g, ["owner"])
        return g

    async def update(self, g: m.Group, name: str | None, description: str | None) -> None:
        if name is not None:
            g.name = name
        if description is not None:
            g.description = description
        await self.session.commit()

    async def delete(self, g: m.Group) -> None:
        await self.session.delete(g)
        await self.session.commit()

    async def members(self, group_id: UUID) -> list[m.User]:
        res = await self.session.execute(
            select(m.User).join(m.GroupMember, m.GroupMember.user_id == m.User.id)
            .where(m.GroupMember.group_id == group_id).order_by(m.User.full_name))
        return list(res.scalars().all())

    async def member_count(self, group_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.GroupMember).where(m.GroupMember.group_id == group_id))
        return int(res.scalar_one())

    async def is_member(self, group_id: UUID, user_id: UUID) -> bool:
        res = await self.session.execute(
            select(m.GroupMember).where(m.GroupMember.group_id == group_id,
                                        m.GroupMember.user_id == user_id))
        return res.scalar_one_or_none() is not None

    async def member_user(self, group_id: UUID, user_id: UUID) -> m.User | None:
        res = await self.session.execute(
            select(m.User).join(m.GroupMember, m.GroupMember.user_id == m.User.id)
            .where(m.GroupMember.group_id == group_id, m.GroupMember.user_id == user_id))
        return res.scalar_one_or_none()

    async def user_by_email(self, email: str) -> m.User | None:
        res = await self.session.execute(
            select(m.User).where(m.User.email == email.strip().lower()))
        return res.scalar_one_or_none()

    async def add_member(self, group_id: UUID, user_id: UUID) -> None:
        self.session.add(m.GroupMember(group_id=group_id, user_id=user_id))
        await self.session.commit()

    async def remove_member(self, group_id: UUID, user_id: UUID) -> None:
        await self.session.execute(delete(m.GroupMember).where(
            m.GroupMember.group_id == group_id, m.GroupMember.user_id == user_id))
        await self.session.execute(delete(m.GroupCourseAssignment).where(
            m.GroupCourseAssignment.group_id == group_id,
            m.GroupCourseAssignment.user_id == user_id))
        await self.session.commit()

    async def _assignment(self, group_id: UUID, course_id: UUID, user_id: UUID | None):
        stmt = select(m.GroupCourseAssignment).where(
            m.GroupCourseAssignment.group_id == group_id,
            m.GroupCourseAssignment.course_id == course_id)
        stmt = stmt.where(m.GroupCourseAssignment.user_id.is_(None) if user_id is None
                          else m.GroupCourseAssignment.user_id == user_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def assignments(self, group_id: UUID) -> list[m.GroupCourseAssignment]:
        res = await self.session.execute(
            select(m.GroupCourseAssignment).where(m.GroupCourseAssignment.group_id == group_id))
        return list(res.scalars().all())

    async def whole_group_count(self, group_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.GroupCourseAssignment).where(
                m.GroupCourseAssignment.group_id == group_id,
                m.GroupCourseAssignment.user_id.is_(None)))
        return int(res.scalar_one())

    async def assign(self, group_id: UUID, course_id: UUID, user_id: UUID | None) -> None:
        if await self._assignment(group_id, course_id, user_id) is None:
            self.session.add(m.GroupCourseAssignment(
                group_id=group_id, course_id=course_id, user_id=user_id, hidden=False))
            await self.session.commit()

    async def unassign(self, group_id: UUID, course_id: UUID, user_id: UUID | None) -> None:
        row = await self._assignment(group_id, course_id, user_id)
        if row is not None:
            await self.session.delete(row)
            await self.session.commit()

    async def set_visibility(self, group_id: UUID, course_id: UUID,
                             user_id: UUID | None, hidden: bool) -> None:
        row = await self._assignment(group_id, course_id, user_id)
        if row is not None:
            row.hidden = hidden
            await self.session.commit()

    async def course(self, course_id: UUID) -> m.Course | None:
        return (await self.session.execute(
            select(m.Course).where(m.Course.id == course_id))).scalar_one_or_none()

    async def _lesson_count(self, course_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.ContentItem).join(m.Topic)
            .where(m.Topic.course_id == course_id, m.ContentItem.type == "lesson"))
        return int(res.scalar_one())

    async def _enrolled_count(self, course_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.Enrollment).where(m.Enrollment.course_id == course_id))
        return int(res.scalar_one())

    async def _rating_agg(self, course_id: UUID) -> tuple[float, int]:
        res = await self.session.execute(
            select(func.avg(m.CourseRating.stars), func.count())
            .select_from(m.CourseRating).where(m.CourseRating.course_id == course_id))
        avg, cnt = res.one()
        return (round(float(avg), 1) if avg is not None else 0.0), int(cnt or 0)

    async def course_fields(self, c: m.Course) -> dict:
        avg, cnt = await self._rating_agg(c.id)
        return dict(
            id=str(c.id), title=c.title, description=c.description or "",
            category=c.category or "", visibility=c.visibility,
            tags=[t.name for t in c.tags], rating=avg, ratingCount=cnt,
            createdAt=c.created_at.isoformat() if c.created_at else "",
            lessonCount=await self._lesson_count(c.id),
            enrolledCount=await self._enrolled_count(c.id),
            ownerName=c.owner.full_name if c.owner else "—",
        )

    async def course_topic_ids(self, course_id: UUID) -> list[UUID]:
        res = await self.session.execute(select(m.Topic.id).where(m.Topic.course_id == course_id))
        return list(res.scalars().all())

    async def member_mastery_scoped(self, user_id: UUID, skill_ids: list[UUID], algo: str) -> int:
        if not skill_ids:
            return 0
        res = await self.session.execute(
            select(func.avg(m.StudentKnowledgeState.mastery_probability)).where(
                m.StudentKnowledgeState.student_id == user_id,
                m.StudentKnowledgeState.skill_id.in_(skill_ids),
                m.StudentKnowledgeState.algorithm == algo))
        v = res.scalar_one_or_none()
        return round(float(v) * 100) if v is not None else 0

    async def course_progress(self, user_id: UUID, course_id: UUID) -> int:
        item_ids = (await self.session.execute(
            select(m.ContentItem.id).join(m.Topic)
            .where(m.Topic.course_id == course_id))).scalars().all()
        total = len(item_ids)
        if total == 0:
            return 0
        done = int((await self.session.execute(
            select(func.count()).select_from(m.ItemCompletion).where(
                m.ItemCompletion.student_id == user_id,
                m.ItemCompletion.item_id.in_(item_ids)))).scalar_one())
        return round(done / total * 100)
