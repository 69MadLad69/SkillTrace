from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Course
from app.infrastructure.db import models as m


class SqlCourseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _enrolled_count(self, course_id: UUID) -> int:
        res = await self.session.execute(
            select(func.count()).select_from(m.Enrollment).where(m.Enrollment.course_id == course_id)
        )
        return int(res.scalar_one())

    async def _rating_agg(self, course_id: UUID) -> tuple[float, int]:
        res = await self.session.execute(
            select(func.avg(m.CourseRating.stars), func.count())
            .select_from(m.CourseRating).where(m.CourseRating.course_id == course_id))
        avg, cnt = res.one()
        return (round(float(avg), 1) if avg is not None else 0.0), int(cnt or 0)

    async def _to_entity(self, row: m.Course) -> Course:
        avg, cnt = await self._rating_agg(row.id)
        return Course(
            id=row.id, owner_id=row.owner_id,
            owner_name=row.owner.full_name if row.owner else "—",
            title=row.title, description=row.description or "",
            category=row.category or "", visibility=row.visibility,
            is_published=row.is_published, tags=[t.name for t in row.tags],
            lesson_count=0, enrolled_count=await self._enrolled_count(row.id),
            rating=avg, rating_count=cnt,
            created_at=row.created_at.isoformat() if row.created_at else "",
        )

    async def popular(self, limit: int = 6) -> list[Course]:
        res = await self.session.execute(
            select(m.Course).where(m.Course.visibility == "public",
                                   m.Course.is_published.is_(True)).limit(limit)
        )
        return [await self._to_entity(r) for r in res.scalars().all()]

    async def search(self, q, category, visibility, tags, viewer_id, limit: int = 0,
                     offset: int = 0, sort: str = "newest"):
        stmt = select(m.Course)
        rows = (await self.session.execute(stmt)).scalars().all()
        matched = []
        for r in rows:
            owned = viewer_id is not None and r.owner_id == viewer_id
            if r.visibility != "public" and not owned:
                continue
            if q:
                ql = q.lower()
                hay = [r.title or "", r.description or "", r.category or "",
                       *[t.name for t in r.tags]]
                if not any(ql in h.lower() for h in hay):
                    continue
            if category and r.category != category:
                continue
            if visibility in ("public", "private") and r.visibility != visibility:
                continue
            tagset = {t.name for t in r.tags}
            if tags and not (set(tags) & tagset):
                continue
            matched.append(r)
        from datetime import datetime, timezone
        _min = datetime.min.replace(tzinfo=timezone.utc)
        if sort == "oldest":
            matched.sort(key=lambda r: r.created_at or _min)
        elif sort == "title":
            matched.sort(key=lambda r: (r.title or "").lower())
        else:
            matched.sort(key=lambda r: r.created_at or _min, reverse=True)
        if limit > 0:
            matched = matched[offset:offset + limit]
        return [await self._to_entity(r) for r in matched]

    async def categories(self) -> list[str]:
        rows = (await self.session.execute(
            select(m.Course.category).where(m.Course.visibility == "public",
                                            m.Course.is_published.is_(True)))).scalars().all()
        return sorted({c for c in rows if c})

    async def get(self, course_id: UUID) -> Course | None:
        res = await self.session.execute(select(m.Course).where(m.Course.id == course_id))
        row = res.scalar_one_or_none()
        return await self._to_entity(row) if row else None

    async def list_owned(self, owner_id: UUID) -> list[Course]:
        res = await self.session.execute(select(m.Course).where(m.Course.owner_id == owner_id))
        return [await self._to_entity(r) for r in res.scalars().all()]

    async def create(self, owner_id, title, description, category, visibility, tags) -> Course:
        course = m.Course(owner_id=owner_id, title=title, description=description,
                          category=category, visibility=visibility, is_published=False)
        for name in tags:
            res = await self.session.execute(select(m.Tag).where(m.Tag.name == name))
            tag = res.scalar_one_or_none() or m.Tag(name=name)
            if tag.id is None:
                self.session.add(tag)
                await self.session.flush()
            course.tags.append(tag)
        self.session.add(course)
        await self.session.commit()
        await self.session.refresh(course, ["tags", "owner"])
        return await self._to_entity(course)

    async def is_enrolled(self, student_id: UUID, course_id: UUID) -> bool:
        res = await self.session.execute(
            select(m.Enrollment).where(m.Enrollment.student_id == student_id,
                                       m.Enrollment.course_id == course_id)
        )
        return res.scalar_one_or_none() is not None

    async def enroll(self, student_id: UUID, course_id: UUID) -> None:
        if not await self.is_enrolled(student_id, course_id):
            self.session.add(m.Enrollment(student_id=student_id, course_id=course_id))
            await self.session.commit()

    async def unenroll(self, student_id: UUID, course_id: UUID) -> None:
        await self.session.execute(delete(m.Enrollment).where(
            m.Enrollment.student_id == student_id, m.Enrollment.course_id == course_id))
        await self.session.commit()

    async def course_id_by_token(self, token: str) -> UUID | None:
        res = await self.session.execute(
            select(m.CourseInvitation.course_id).where(m.CourseInvitation.token == token,
                                                       m.CourseInvitation.is_active.is_(True)))
        return res.scalar_one_or_none()

    async def is_member(self, user_id: UUID, course_id: UUID) -> bool:
        res = await self.session.execute(
            select(m.CourseMember).where(m.CourseMember.course_id == course_id,
                                         m.CourseMember.user_id == user_id))
        return res.scalar_one_or_none() is not None

    async def add_member(self, course_id: UUID, user_id: UUID) -> None:
        exists = (await self.session.execute(
            select(m.CourseMember).where(m.CourseMember.course_id == course_id,
                                         m.CourseMember.user_id == user_id))).scalar_one_or_none()
        if exists is None:
            self.session.add(m.CourseMember(course_id=course_id, user_id=user_id))
            await self.session.commit()
