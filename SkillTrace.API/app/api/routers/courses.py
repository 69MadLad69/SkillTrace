from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.course_service import (CourseService, Forbidden, NotFound)
from app.application.dto import CourseOut, CreateCourseBody
from app.api.deps import current_user, get_course_service, optional_user
from app.domain.entities import Course, User

router = APIRouter(tags=["courses"])


def _out(c: Course) -> CourseOut:
    return CourseOut(
        id=str(c.id), title=c.title, description=c.description, category=c.category,
        visibility=c.visibility, tags=c.tags, rating=c.rating, ratingCount=c.rating_count,
        lessonCount=c.lesson_count, enrolledCount=c.enrolled_count, ownerName=c.owner_name,
        createdAt=c.created_at,
    )


@router.get("/courses/popular", response_model=list[CourseOut])
async def popular(svc: CourseService = Depends(get_course_service)):
    return [_out(c) for c in await svc.popular()]


@router.get("/catalog/search", response_model=list[CourseOut])
async def search(q: str = "", tags: str = "", category: str = "", visibility: str = "",
                 limit: int = 0, offset: int = 0, sort: str = "newest",
                 user: User | None = Depends(optional_user),
                 svc: CourseService = Depends(get_course_service)):
    tag_list = [t.strip().lower() for t in tags.split(",") if t.strip()]
    viewer = user.id if user else None
    return [_out(c) for c in await svc.search(q, category, visibility, tag_list, viewer, limit, offset, sort)]


@router.get("/catalog/categories", response_model=list[str])
async def categories(svc: CourseService = Depends(get_course_service)):
    return await svc.categories()


@router.post("/my/courses", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
async def create_course(body: CreateCourseBody, user: User = Depends(current_user),
                        svc: CourseService = Depends(get_course_service)):
    c = await svc.create(user.id, body.title, body.description, body.category,
                         body.visibility, body.tags)
    return _out(c)


@router.post("/courses/{course_id}/enroll", status_code=status.HTTP_204_NO_CONTENT)
async def enroll(course_id: UUID, user: User = Depends(current_user),
                 svc: CourseService = Depends(get_course_service)):
    try:
        await svc.enroll(user.id, course_id)
    except NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    except Forbidden:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This course is private")


@router.delete("/courses/{course_id}/enroll", status_code=status.HTTP_204_NO_CONTENT)
async def leave_course(course_id: UUID, user: User = Depends(current_user),
                       svc: CourseService = Depends(get_course_service)):
    try:
        await svc.leave(user.id, course_id)
    except NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")


@router.post("/courses/join/{token}", response_model=CourseOut)
async def join_by_token(token: str, user: User = Depends(current_user),
                        svc: CourseService = Depends(get_course_service)):
    try:
        return _out(await svc.join_by_token(user.id, token))
    except NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Посилання недійсне або скасоване")
