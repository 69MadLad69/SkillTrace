from __future__ import annotations

from uuid import UUID

from app.domain.entities import Course
from app.domain.repositories import CourseRepository


class NotFound(Exception): ...
class Forbidden(Exception): ...


class CourseService:
    def __init__(self, courses: CourseRepository):
        self.courses = courses

    async def popular(self) -> list[Course]:
        return await self.courses.popular()

    async def search(self, q, category, visibility, tags, viewer_id, limit=0, offset=0, sort="newest"):
        return await self.courses.search(q, category, visibility, tags or [], viewer_id, limit, offset, sort)

    async def categories(self):
        return await self.courses.categories()

    async def detail(self, course_id: UUID, viewer_id: UUID | None) -> Course:
        course = await self.courses.get(course_id)
        if course is None:
            raise NotFound()
        if course.visibility != "public" and course.owner_id != viewer_id:
            raise Forbidden()
        return course

    async def my_courses(self, owner_id: UUID) -> list[Course]:
        return await self.courses.list_owned(owner_id)

    async def create(self, owner_id, title, description, category, visibility, tags) -> Course:
        vis = visibility if visibility in ("public", "private") else "public"
        clean_tags = [t.strip().lower() for t in tags if t.strip()]
        return await self.courses.create(owner_id, title, description, category, vis, clean_tags)

    async def enroll(self, student_id: UUID, course_id: UUID) -> None:
        course = await self.courses.get(course_id)
        if course is None:
            raise NotFound()
        if course.visibility != "public" and course.owner_id != student_id:
            raise Forbidden()
        await self.courses.enroll(student_id, course_id)

    async def leave(self, student_id: UUID, course_id: UUID) -> None:
        course = await self.courses.get(course_id)
        if course is None:
            raise NotFound()
        await self.courses.unenroll(student_id, course_id)

    async def join_by_token(self, student_id: UUID, token: str) -> Course:
        course_id = await self.courses.course_id_by_token(token)
        if course_id is None:
            raise NotFound()
        await self.courses.enroll(student_id, course_id)
        await self.courses.add_member(course_id, student_id)
        return await self.courses.get(course_id)
