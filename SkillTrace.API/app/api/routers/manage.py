from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import manage_service as ms
from app.application.dto import (AddMemberBody, CourseAnalyticsOut, CourseContent,
                                 CourseStudentOut, CreateTagBody, InviteState,
                                 ManagedCourseDetailOut, ManagedCourseOut,
                                 StudentCourseStatsOut, UpdateCourseBody)
from app.api.deps import current_user, get_session
from app.domain.entities import User
from app.infrastructure.repositories.manage_repo import ManageRepository

router = APIRouter(tags=["manage"])


def _svc(session: AsyncSession = Depends(get_session)) -> ms.ManageService:
    return ms.ManageService(ManageRepository(session))


def _forbidden():
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your course")


@router.get("/my/courses", response_model=list[ManagedCourseOut])
async def list_mine(user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    return await svc.list_mine(user.id)


@router.get("/my/courses/{course_id}", response_model=ManagedCourseDetailOut)
async def detail(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.detail(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.patch("/my/courses/{course_id}", response_model=ManagedCourseDetailOut)
async def update(course_id: UUID, body: UpdateCourseBody, user: User = Depends(current_user),
                 svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.update(course_id, user.id, body)
    except ms.Forbidden:
        _forbidden()


@router.delete("/my/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        await svc.delete(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.post("/my/courses/{course_id}/invite", response_model=InviteState)
async def enable_invite(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.enable_invite(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.delete("/my/courses/{course_id}/invite", response_model=InviteState)
async def disable_invite(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.disable_invite(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.get("/my/courses/{course_id}/content", response_model=CourseContent)
async def get_content(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.get_content(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.put("/my/courses/{course_id}/content", response_model=CourseContent)
async def put_content(course_id: UUID, body: CourseContent, user: User = Depends(current_user),
                      svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.put_content(course_id, user.id, body)
    except ms.Forbidden:
        _forbidden()


@router.get("/my/courses/{course_id}/analytics", response_model=CourseAnalyticsOut)
async def analytics(course_id: UUID, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.analytics(course_id, user.id)
    except ms.Forbidden:
        _forbidden()


@router.get("/my/courses/{course_id}/students", response_model=list[CourseStudentOut])
async def students(course_id: UUID, search: str = "", filter: str = "all",
                   user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.students(course_id, user.id, search, filter)
    except ms.Forbidden:
        _forbidden()


@router.get("/my/courses/{course_id}/students/{student_id}", response_model=StudentCourseStatsOut)
async def student_stats(course_id: UUID, student_id: UUID, user: User = Depends(current_user),
                        svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.student_stats(course_id, user.id, student_id)
    except ms.Forbidden:
        _forbidden()
    except ms.StudentNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Студента не записано на цей курс")


@router.post("/my/courses/{course_id}/students", response_model=CourseStudentOut,
             status_code=status.HTTP_201_CREATED)
async def add_student(course_id: UUID, body: AddMemberBody, user: User = Depends(current_user),
                      svc: ms.ManageService = Depends(_svc)):
    try:
        return await svc.add_student_by_email(course_id, user.id, body.email)
    except ms.Forbidden:
        _forbidden()
    except ms.StudentNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Користувача з такою поштою не знайдено")


@router.delete("/my/courses/{course_id}/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_student(course_id: UUID, student_id: UUID, user: User = Depends(current_user),
                         svc: ms.ManageService = Depends(_svc)):
    try:
        await svc.remove_student(course_id, user.id, student_id)
    except ms.Forbidden:
        _forbidden()


@router.get("/tags", response_model=list[str])
async def search_tags(q: str = "", svc: ms.ManageService = Depends(_svc)):
    return await svc.repo.search_tags(q)


@router.post("/tags", response_model=str, status_code=status.HTTP_201_CREATED)
async def create_tag(body: CreateTagBody, user: User = Depends(current_user), svc: ms.ManageService = Depends(_svc)):
    return await svc.repo.create_tag(body.name)
