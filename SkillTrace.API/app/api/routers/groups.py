from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import group_service as gs
from app.application.dto import (AddMemberBody, AssignBody, AssignedCourseOut,
                                 CreateGroupBody, GroupDetailOut, GroupSummaryOut,
                                 GroupViewOut, MemberProgressOut, MemberStatsOut,
                                 UpdateGroupBody, VisibilityBody)
from app.api.deps import current_user, get_session
from app.domain.entities import User
from app.infrastructure.repositories.group_repo import ManageGroupRepository

router = APIRouter(tags=["groups"])


def _svc(session: AsyncSession = Depends(get_session)) -> gs.GroupService:
    return gs.GroupService(ManageGroupRepository(session))


def _member_uuid(member_id: str | None) -> UUID | None:
    if member_id is None:
        return None
    try:
        return UUID(member_id)
    except ValueError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Invalid member id")


def _course_uuid(course_id: str) -> UUID:
    try:
        return UUID(course_id)
    except ValueError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Invalid course id")


def _raise(e: Exception):
    if isinstance(e, gs.NotFound):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Не знайдено")
    if isinstance(e, gs.Forbidden):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Немає доступу")
    if isinstance(e, gs.Conflict):
        raise HTTPException(status.HTTP_409_CONFLICT, "Користувач вже в групі")
    raise e


@router.get("/my/groups", response_model=list[GroupSummaryOut])
async def my_groups(user: User = Depends(current_user), svc: gs.GroupService = Depends(_svc)):
    return await svc.list_mine(user.id)


@router.post("/my/groups", response_model=GroupSummaryOut, status_code=status.HTTP_201_CREATED)
async def create_group(body: CreateGroupBody, user: User = Depends(current_user),
                       svc: gs.GroupService = Depends(_svc)):
    return await svc.create(user.id, body.name, body.description)


@router.get("/my/groups/{group_id}", response_model=GroupDetailOut)
async def group_detail(group_id: UUID, user: User = Depends(current_user),
                       svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.detail(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.patch("/my/groups/{group_id}", response_model=GroupDetailOut)
async def update_group(group_id: UUID, body: UpdateGroupBody, user: User = Depends(current_user),
                       svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.update(group_id, user.id, body.name, body.description)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.delete("/my/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(group_id: UUID, user: User = Depends(current_user),
                       svc: gs.GroupService = Depends(_svc)):
    try:
        await svc.delete(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.post("/my/groups/{group_id}/members", response_model=GroupDetailOut)
async def add_member(group_id: UUID, body: AddMemberBody, user: User = Depends(current_user),
                     svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.add_member(group_id, user.id, body.email)
    except (gs.NotFound, gs.Forbidden, gs.Conflict) as e:
        _raise(e)


@router.delete("/my/groups/{group_id}/members/{member_id}", response_model=GroupDetailOut)
async def remove_member(group_id: UUID, member_id: UUID, user: User = Depends(current_user),
                        svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.remove_member(group_id, user.id, member_id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.post("/my/groups/{group_id}/assign", response_model=GroupDetailOut)
async def assign_course(group_id: UUID, body: AssignBody, user: User = Depends(current_user),
                        svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.assign(group_id, user.id, _course_uuid(body.courseId), _member_uuid(body.memberId))
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.delete("/my/groups/{group_id}/assign", response_model=GroupDetailOut)
async def unassign_course(group_id: UUID, body: AssignBody, user: User = Depends(current_user),
                          svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.unassign(group_id, user.id, _course_uuid(body.courseId), _member_uuid(body.memberId))
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.post("/my/groups/{group_id}/assign/visibility", response_model=GroupDetailOut)
async def set_assign_visibility(group_id: UUID, body: VisibilityBody, user: User = Depends(current_user),
                                svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.set_visibility(group_id, user.id, _course_uuid(body.courseId),
                                        _member_uuid(body.memberId), body.hidden)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.get("/my/groups/{group_id}/members/{member_id}", response_model=MemberStatsOut)
async def member_stats(group_id: UUID, member_id: UUID, user: User = Depends(current_user),
                       svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.member_stats(group_id, user.id, member_id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.get("/my/groups/{group_id}/progress", response_model=list[MemberProgressOut])
async def group_progress(group_id: UUID, user: User = Depends(current_user),
                         svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.progress(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.get("/me/groups", response_model=list[GroupSummaryOut])
async def groups_im_in(user: User = Depends(current_user), svc: gs.GroupService = Depends(_svc)):
    return await svc.groups_im_in(user.id)


@router.delete("/me/groups/{group_id}/membership", status_code=status.HTTP_204_NO_CONTENT)
async def leave_group(group_id: UUID, user: User = Depends(current_user),
                      svc: gs.GroupService = Depends(_svc)):
    try:
        await svc.leave(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.get("/groups/{group_id}", response_model=GroupViewOut)
async def group_view(group_id: UUID, user: User = Depends(current_user),
                     svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.view(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)


@router.get("/groups/{group_id}/courses", response_model=list[AssignedCourseOut])
async def group_courses(group_id: UUID, user: User = Depends(current_user),
                        svc: gs.GroupService = Depends(_svc)):
    try:
        return await svc.my_group_courses(group_id, user.id)
    except (gs.NotFound, gs.Forbidden) as e:
        _raise(e)
