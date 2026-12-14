from __future__ import annotations

from uuid import UUID

from app.application.dto import (CourseAnalyticsOut, CourseContent, CourseStudentOut,
                                 InviteState, ManagedCourseDetailOut, ManagedCourseOut,
                                 SkillBreakdown, StudentCourseStatsOut)
from app.infrastructure.repositories.manage_repo import ManageRepository


class NotFound(Exception): ...
class Forbidden(Exception): ...
class StudentNotFound(Exception): ...


class ManageService:
    def __init__(self, repo: ManageRepository):
        self.repo = repo

    async def _owned(self, course_id: UUID, owner_id: UUID):
        c = await self.repo.owned(course_id, owner_id)
        if c is None:
            raise Forbidden()
        return c

    async def _managed_fields(self, c) -> dict:
        avg, cnt = await self.repo.rating_agg(c.id)
        return dict(
            id=str(c.id), title=c.title, description=c.description or "", category=c.category or "",
            visibility=c.visibility, tags=[t.name for t in c.tags], rating=avg, ratingCount=cnt,
            createdAt=c.created_at.isoformat() if c.created_at else "",
            lessonCount=await self.repo.lesson_count(c.id),
            enrolledCount=await self.repo.student_count(c.id), ownerName=c.owner.full_name if c.owner else "—",
            isPublished=c.is_published, aiExplanations=c.ai_explanations,
            studentCount=await self.repo.student_count(c.id),
            avgMastery=await self.repo.avg_mastery(c.id), memberCount=await self.repo.member_count(c),
        )

    async def list_mine(self, owner_id: UUID) -> list[ManagedCourseOut]:
        return [ManagedCourseOut(**await self._managed_fields(c)) for c in await self.repo.list_owned(owner_id)]

    async def detail(self, course_id: UUID, owner_id: UUID) -> ManagedCourseDetailOut:
        c = await self._owned(course_id, owner_id)
        enabled, url = await self.repo.invite_state(course_id)
        return ManagedCourseDetailOut(**await self._managed_fields(c),
                                      invite=InviteState(enabled=enabled, url=url))

    async def update(self, course_id, owner_id, body) -> ManagedCourseDetailOut:
        c = await self._owned(course_id, owner_id)
        await self.repo.update(c, body)
        return await self.detail(course_id, owner_id)

    async def delete(self, course_id, owner_id) -> None:
        c = await self._owned(course_id, owner_id)
        await self.repo.delete(c)

    async def enable_invite(self, course_id, owner_id) -> InviteState:
        await self._owned(course_id, owner_id)
        await self.repo.enable_invite(course_id)
        enabled, url = await self.repo.invite_state(course_id)
        return InviteState(enabled=enabled, url=url)

    async def disable_invite(self, course_id, owner_id) -> InviteState:
        await self._owned(course_id, owner_id)
        await self.repo.disable_invite(course_id)
        return InviteState(enabled=False, url=None)

    async def get_content(self, course_id, owner_id) -> CourseContent:
        await self._owned(course_id, owner_id)
        return CourseContent(topics=await self.repo.get_content(course_id))

    async def put_content(self, course_id, owner_id, content: CourseContent) -> CourseContent:
        await self._owned(course_id, owner_id)
        await self.repo.put_content(course_id, content.topics)
        return CourseContent(topics=await self.repo.get_content(course_id))

    async def analytics(self, course_id, owner_id) -> CourseAnalyticsOut:
        c = await self._owned(course_id, owner_id)
        sc = await self.repo.student_count(course_id)
        am = await self.repo.avg_mastery(course_id)
        rows = await self.repo.topic_mastery_rows(course_id)
        dist = [0, 0, 0, 0, 0]
        for _title, avg, _s in rows:
            dist[min(4, avg // 20)] += 1
        topics = [SkillBreakdown(topic=t, avgMastery=a, studentsStruggling=s) for t, a, s in rows]
        return CourseAnalyticsOut(courseId=str(course_id), title=c.title, studentCount=sc,
                                  avgMastery=am, completionRate=0, masteryDistribution=dist, topics=topics)

    async def students(self, course_id, owner_id, search: str, filt: str) -> list[CourseStudentOut]:
        await self._owned(course_id, owner_id)
        out = []
        for u in await self.repo.students(course_id):
            mastery = await self.repo.student_overall_mastery(course_id, u.id)
            status = "completed" if mastery >= 90 else "at_risk" if mastery < 40 else "active"
            if search and search.lower() not in u.full_name.lower() and search.lower() not in u.email.lower():
                continue
            if filt in ("active", "at_risk", "completed") and status != filt:
                continue
            out.append(CourseStudentOut(id=str(u.id), fullName=u.full_name, email=u.email,
                                        mastery=mastery, lastActive="", status=status))
        return out

    async def remove_student(self, course_id, owner_id, student_id) -> None:
        await self._owned(course_id, owner_id)
        await self.repo.remove_student(course_id, student_id)

    async def add_student_by_email(self, course_id, owner_id, email) -> CourseStudentOut:
        await self._owned(course_id, owner_id)
        u = await self.repo.user_by_email(email)
        if u is None:
            raise StudentNotFound()
        await self.repo.enroll_user(course_id, u.id)
        mastery = await self.repo.student_overall_mastery(course_id, u.id)
        status = "completed" if mastery >= 90 else "at_risk" if mastery < 40 else "active"
        return CourseStudentOut(id=str(u.id), fullName=u.full_name, email=u.email,
                                mastery=mastery, lastActive="", status=status)

    async def student_stats(self, course_id, owner_id, student_id) -> StudentCourseStatsOut:
        c = await self._owned(course_id, owner_id)
        student = await self.repo.student_in_course(course_id, student_id)
        if student is None:
            raise StudentNotFound()
        rows = await self.repo.student_topic_mastery_rows(course_id, student_id)
        topics = [SkillBreakdown(topic=title, avgMastery=mastery, studentsStruggling=0)
                  for title, mastery in rows]
        overall = round(sum(t.avgMastery for t in topics) / len(topics)) if topics else 0
        return StudentCourseStatsOut(
            studentId=str(student.id), fullName=student.full_name, courseId=str(c.id),
            overallMastery=overall,
            lessonsCompleted=await self.repo.student_completed_by_type(course_id, student_id, "lesson"),
            quizzesPassed=await self.repo.student_completed_by_type(course_id, student_id, "quiz"),
            topics=topics)
