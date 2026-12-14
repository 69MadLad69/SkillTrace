from __future__ import annotations

from uuid import UUID

from app.application.dto import (CourseKnowledgeOut, KnowledgeAnalysisOut,
                                 SkillMasteryOut)
from app.infrastructure.repositories.analysis_repo import AnalysisRepository
from app.infrastructure.repositories.group_repo import ManageGroupRepository


class NotFound(Exception): ...
class Forbidden(Exception): ...


class AnalysisService:
    def __init__(self, repo: AnalysisRepository, groups: ManageGroupRepository):
        self.repo = repo
        self.groups = groups
        self.session = repo.session

    async def _skill_rows(self, student_id: UUID, course_id: UUID) -> list[SkillMasteryOut]:
        algo = await self.repo.course_algorithm(course_id)
        rows: list[SkillMasteryOut] = []
        for t in await self.repo.topics(course_id):
            active = await self.repo.materialized_mastery(student_id, t.id, algo)
            bkt = await self.repo.materialized_mastery(student_id, t.id, "bkt")
            irt = await self.repo.materialized_mastery(student_id, t.id, "irt")
            rows.append(SkillMasteryOut(skillId=str(t.id), title=t.title,
                                        mastery=round(active * 100),
                                        bkt=round(bkt * 100), irt=round(irt * 100)))
        return rows

    async def _analysis(self, student_id: UUID, course_ids: list[UUID]) -> KnowledgeAnalysisOut:
        courses: list[CourseKnowledgeOut] = []
        all_skills: list[SkillMasteryOut] = []
        for cid in course_ids:
            c = await self.repo.course(cid)
            if c is None:
                continue
            rows = await self._skill_rows(student_id, cid)
            n = len(rows) or 1
            overall = round(sum(r.mastery for r in rows) / n) if rows else 0
            overall_bkt = round(sum(r.bkt for r in rows) / n) if rows else 0
            overall_irt = round(sum(r.irt for r in rows) / n) if rows else 0
            courses.append(CourseKnowledgeOut(courseId=str(cid), title=c.title,
                                              algorithm=await self.repo.course_algorithm(cid),
                                              overall=overall, overallBkt=overall_bkt,
                                              overallIrt=overall_irt,
                                              createdAt=c.created_at.isoformat() if c.created_at else "",
                                              skills=rows))
            all_skills.extend(rows)
        overall = round(sum(s.mastery for s in all_skills) / len(all_skills)) if all_skills else 0
        strengths = sorted(all_skills, key=lambda s: s.mastery, reverse=True)[:3]
        weaknesses = sorted(all_skills, key=lambda s: s.mastery)[:3]
        return KnowledgeAnalysisOut(overall=overall, strengths=strengths,
                                    weaknesses=weaknesses, courses=courses)

    async def my_knowledge(self, student_id: UUID) -> KnowledgeAnalysisOut:
        course_ids = await self.repo.enrolled_course_ids(student_id)
        return await self._analysis(student_id, course_ids)

    async def member_knowledge(self, group_id: UUID, owner_id: UUID,
                               member_id: UUID) -> KnowledgeAnalysisOut:
        g = await self.groups.get(group_id)
        if g is None:
            raise NotFound()
        if g.owner_id != owner_id:
            raise Forbidden()
        if await self.groups.member_user(group_id, member_id) is None:
            raise NotFound()
        course_ids: list[UUID] = []
        for a in await self.groups.assignments(group_id):
            if a.user_id is None or a.user_id == member_id:
                if a.course_id not in course_ids:
                    course_ids.append(a.course_id)
        return await self._analysis(member_id, course_ids)
