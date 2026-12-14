from __future__ import annotations

from uuid import UUID

from app.application.dto import (AssignedCourseOut, CourseOut, CourseProgressOut,
                                 GroupCourseOut, GroupDetailOut, GroupMemberOut,
                                 GroupMemberViewOut, GroupSummaryOut, GroupViewOut,
                                 MemberProgressOut, MemberStatsOut)
from app.infrastructure.db import models as m
from app.infrastructure.repositories.group_repo import ManageGroupRepository


class NotFound(Exception): ...
class Forbidden(Exception): ...
class Conflict(Exception): ...


class GroupService:
    def __init__(self, repo: ManageGroupRepository):
        self.repo = repo

    async def _owned(self, group_id: UUID, owner_id: UUID) -> m.Group:
        g = await self.repo.get(group_id)
        if g is None:
            raise NotFound()
        if g.owner_id != owner_id:
            raise Forbidden()
        return g

    def _role(self, g: m.Group, user_id: UUID) -> str:
        return "owner" if g.owner_id == user_id else "member"

    async def _assignable_ok(self, course_id: UUID, owner_id: UUID) -> bool:
        c = await self.repo.course(course_id)
        return c is not None and (c.visibility == "public" or c.owner_id == owner_id)

    async def _summary(self, g: m.Group, user_id: UUID) -> GroupSummaryOut:
        return GroupSummaryOut(
            id=str(g.id), name=g.name, description=g.description,
            ownerName=g.owner.full_name if g.owner else "—",
            memberCount=await self.repo.member_count(g.id),
            courseCount=await self.repo.whole_group_count(g.id),
            role=self._role(g, user_id),
        )

    async def _member_skill_ids(self, assignments, member_id, cache: dict) -> list:
        course_ids = {a.course_id for a in assignments
                      if a.user_id is None or a.user_id == member_id}
        skills: list = []
        for cid in course_ids:
            if cid not in cache:
                cache[cid] = await self.repo.course_topic_ids(cid)
            skills.extend(cache[cid])
        return skills

    async def _member_mastery(self, assignments, member_id, cache: dict) -> tuple[int, int]:
        skills = await self._member_skill_ids(assignments, member_id, cache)
        bkt = await self.repo.member_mastery_scoped(member_id, skills, "bkt")
        irt = await self.repo.member_mastery_scoped(member_id, skills, "irt")
        return bkt, irt

    async def _detail(self, g: m.Group, user_id: UUID) -> GroupDetailOut:
        assignments = await self.repo.assignments(g.id)
        cache: dict = {}
        members = []
        for u in await self.repo.members(g.id):
            bkt, irt = await self._member_mastery(assignments, u.id, cache)
            members.append(GroupMemberOut(id=str(u.id), fullName=u.full_name, email=u.email,
                                          mastery=bkt, bkt=bkt, irt=irt))
        group_courses: list[GroupCourseOut] = []
        for a in assignments:
            if a.user_id is not None:
                continue
            c = await self.repo.course(a.course_id)
            if c is not None:
                group_courses.append(GroupCourseOut(**await self.repo.course_fields(c), hidden=a.hidden))
        return GroupDetailOut(**(await self._summary(g, user_id)).model_dump(),
                              members=members, groupCourses=group_courses)

    async def list_mine(self, owner_id: UUID) -> list[GroupSummaryOut]:
        return [await self._summary(g, owner_id) for g in await self.repo.list_owned(owner_id)]

    async def create(self, owner_id: UUID, name: str, description: str) -> GroupSummaryOut:
        g = await self.repo.create(owner_id, name, description)
        return await self._summary(g, owner_id)

    async def detail(self, group_id: UUID, owner_id: UUID) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        return await self._detail(g, owner_id)

    async def update(self, group_id, owner_id, name, description) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        await self.repo.update(g, name, description)
        return await self._detail(g, owner_id)

    async def delete(self, group_id, owner_id) -> None:
        g = await self._owned(group_id, owner_id)
        await self.repo.delete(g)

    async def add_member(self, group_id, owner_id, email) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        u = await self.repo.user_by_email(email)
        if u is None:
            raise NotFound()
        if await self.repo.is_member(group_id, u.id):
            raise Conflict()
        await self.repo.add_member(group_id, u.id)
        return await self._detail(g, owner_id)

    async def remove_member(self, group_id, owner_id, member_id: UUID) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        await self.repo.remove_member(group_id, member_id)
        return await self._detail(g, owner_id)

    async def leave(self, group_id, user_id) -> None:
        g = await self.repo.get(group_id)
        if g is None:
            raise NotFound()
        if g.owner_id == user_id:
            raise Forbidden()
        if not await self.repo.is_member(group_id, user_id):
            raise NotFound()
        await self.repo.remove_member(group_id, user_id)

    async def assign(self, group_id, owner_id, course_id: UUID, member_id: UUID | None) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        if not await self._assignable_ok(course_id, owner_id):
            raise Forbidden()
        await self.repo.assign(group_id, course_id, member_id)
        return await self._detail(g, owner_id)

    async def unassign(self, group_id, owner_id, course_id: UUID, member_id: UUID | None) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        await self.repo.unassign(group_id, course_id, member_id)
        return await self._detail(g, owner_id)

    async def set_visibility(self, group_id, owner_id, course_id: UUID,
                             member_id: UUID | None, hidden: bool) -> GroupDetailOut:
        g = await self._owned(group_id, owner_id)
        await self.repo.set_visibility(group_id, course_id, member_id, hidden)
        return await self._detail(g, owner_id)

    async def member_stats(self, group_id, owner_id, member_id: UUID) -> MemberStatsOut:
        await self._owned(group_id, owner_id)
        u = await self.repo.member_user(group_id, member_id)
        if u is None:
            raise NotFound()
        assignments = await self.repo.assignments(group_id)
        group_courses: list[CourseOut] = []
        individual_courses: list[CourseOut] = []
        for a in assignments:
            c = await self.repo.course(a.course_id)
            if c is None:
                continue
            fields = CourseOut(**await self.repo.course_fields(c))
            if a.user_id is None:
                group_courses.append(fields)
            elif a.user_id == member_id:
                individual_courses.append(fields)
        bkt, irt = await self._member_mastery(assignments, member_id, {})
        return MemberStatsOut(id=str(u.id), fullName=u.full_name, email=u.email,
                              mastery=bkt, bkt=bkt, irt=irt,
                              groupCourses=group_courses, individualCourses=individual_courses)

    async def progress(self, group_id, owner_id) -> list[MemberProgressOut]:
        g = await self._owned(group_id, owner_id)
        assigns = await self.repo.assignments(group_id)
        whole = [a for a in assigns if a.user_id is None]
        cache: dict = {}
        out: list[MemberProgressOut] = []
        for u in await self.repo.members(g.id):
            rows: list[CourseProgressOut] = []
            for a in whole:
                c = await self.repo.course(a.course_id)
                if c is not None:
                    rows.append(CourseProgressOut(courseId=str(c.id), title=c.title, scope="group",
                                                  progress=await self.repo.course_progress(u.id, c.id)))
            for a in assigns:
                if a.user_id == u.id:
                    c = await self.repo.course(a.course_id)
                    if c is not None:
                        rows.append(CourseProgressOut(courseId=str(c.id), title=c.title, scope="individual",
                                                      progress=await self.repo.course_progress(u.id, c.id)))
            avg = round(sum(r.progress for r in rows) / len(rows)) if rows else 0
            bkt, irt = await self._member_mastery(assigns, u.id, cache)
            out.append(MemberProgressOut(id=str(u.id), fullName=u.full_name, email=u.email,
                                         courses=rows, average=avg, masteryBkt=bkt, masteryIrt=irt))
        return out

    async def view(self, group_id: UUID, user_id: UUID) -> GroupViewOut:
        g = await self.repo.get(group_id)
        if g is None:
            raise NotFound()
        if g.owner_id != user_id and not await self.repo.is_member(group_id, user_id):
            raise Forbidden()
        members = [GroupMemberViewOut(id=str(u.id), fullName=u.full_name, email=u.email)
                   for u in await self.repo.members(group_id)]
        return GroupViewOut(id=str(g.id), name=g.name, description=g.description,
                            ownerName=g.owner.full_name if g.owner else "—",
                            role=self._role(g, user_id), members=members)

    async def groups_im_in(self, user_id: UUID) -> list[GroupSummaryOut]:
        return [await self._summary(g, user_id) for g in await self.repo.list_joined(user_id)]

    async def my_group_courses(self, group_id: UUID, user_id: UUID) -> list[AssignedCourseOut]:
        g = await self.repo.get(group_id)
        if g is None:
            raise NotFound()
        if not await self.repo.is_member(group_id, user_id):
            raise Forbidden()
        out: list[AssignedCourseOut] = []
        for a in await self.repo.assignments(group_id):
            if a.hidden:
                continue
            if a.user_id is None:
                scope = "group"
            elif a.user_id == user_id:
                scope = "individual"
            else:
                continue
            c = await self.repo.course(a.course_id)
            if c is not None:
                out.append(AssignedCourseOut(**await self.repo.course_fields(c), scope=scope))
        return out
