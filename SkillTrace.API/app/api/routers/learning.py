from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import learning_service as ls
from app.application.dto import (CourseDetailOut, CourseMasteryOut, EnrolledCourseOut,
                                 ItemOut, NextItemOut, StudentItemOut, SubmitBody,
                                 SubmitResultOut, TopicOut)
from app.api.deps import current_user, get_course_repo, get_session, optional_user
from app.application.course_service import CourseService
from app.api.deps import get_course_service
from app.domain.entities import User
from app.infrastructure.repositories.course_repo import SqlCourseRepository
from app.infrastructure.repositories.learning_repo import LearningRepository

router = APIRouter(tags=["learning"])


def _svc(session: AsyncSession = Depends(get_session)) -> ls.LearningService:
    return ls.LearningService(LearningRepository(session))


def _course_out_fields(c) -> dict:
    return dict(id=str(c.id), title=c.title, description=c.description, category=c.category,
                visibility=c.visibility, tags=c.tags, rating=c.rating, ratingCount=c.rating_count,
                lessonCount=c.lesson_count, enrolledCount=c.enrolled_count, ownerName=c.owner_name,
                createdAt=c.created_at)


@router.get("/courses/enrolled", response_model=list[EnrolledCourseOut])
async def enrolled(user: User = Depends(current_user),
                   courses: SqlCourseRepository = Depends(get_course_repo),
                   svc: ls.LearningService = Depends(_svc)):
    out = []
    for cid in await svc.repo.enrolled_course_ids(user.id):
        c = await courses.get(cid)
        if not c:
            continue
        _t, progress, _n = await svc.course_topics(user.id, cid, enrolled=True)
        label = await svc.next_topic_label(user.id, cid)
        out.append(EnrolledCourseOut(**_course_out_fields(c), progress=progress or 0, nextTopic=label))
    return out


@router.get("/courses/recommended", response_model=list[EnrolledCourseOut])
async def recommended(user: User = Depends(current_user),
                      courses: SqlCourseRepository = Depends(get_course_repo),
                      svc: ls.LearningService = Depends(_svc)):
    enrolled_ids = set(await svc.repo.enrolled_course_ids(user.id))
    recs = await courses.popular(limit=12)
    out = []
    for c in recs:
        if c.id in enrolled_ids:
            continue
        out.append(EnrolledCourseOut(**_course_out_fields(c), progress=0, nextTopic="—"))
    return out[:6]


@router.get("/courses/{course_id}", response_model=CourseDetailOut)
async def detail(course_id: UUID, user: User | None = Depends(optional_user),
                 courses: SqlCourseRepository = Depends(get_course_repo),
                 svc: ls.LearningService = Depends(_svc)):
    c = await courses.get(course_id)
    if c is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    enrolled_flag = user is not None and await courses.is_enrolled(user.id, course_id)
    if c.visibility != "public":
        allowed = user is not None and (
            c.owner_id == user.id or enrolled_flag or await courses.is_member(user.id, course_id))
        if not allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "This course is private")
    topics, progress, next_item = await svc.course_topics(user.id if user else None, course_id, enrolled_flag)
    ai_on = await svc.repo.course_ai_explanations(course_id)
    is_owner = user is not None and c.owner_id == user.id
    return CourseDetailOut(**_course_out_fields(c), enrolled=enrolled_flag,
                           progress=progress, nextItemId=next_item,
                           aiExplanations=ai_on, isOwner=is_owner, topics=topics)


@router.get("/courses/{course_id}/items/{item_id}", response_model=StudentItemOut)
async def get_item(course_id: UUID, item_id: UUID, user: User = Depends(current_user),
                   svc: ls.LearningService = Depends(_svc)):
    try:
        return await svc.get_item(user.id, course_id, item_id)
    except ls.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")


@router.post("/courses/{course_id}/items/{item_id}/complete", response_model=SubmitResultOut)
async def complete(course_id: UUID, item_id: UUID, user: User = Depends(current_user),
                   svc: ls.LearningService = Depends(_svc)):
    try:
        return await svc.complete(user.id, course_id, item_id)
    except ls.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")


@router.post("/courses/{course_id}/items/{item_id}/submit", response_model=SubmitResultOut)
async def submit(course_id: UUID, item_id: UUID, body: SubmitBody,
                 user: User = Depends(current_user),
                 session: AsyncSession = Depends(get_session),
                 svc: ls.LearningService = Depends(_svc)):
    try:
        return await svc.submit(session, user.id, course_id, item_id, body.answers)
    except ls.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    except ls.NotAQuiz:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Not a quiz")


@router.get("/courses/{course_id}/mastery", response_model=CourseMasteryOut)
async def mastery(course_id: UUID, user: User = Depends(current_user),
                  session: AsyncSession = Depends(get_session),
                  svc: ls.LearningService = Depends(_svc)):
    return await svc.course_mastery(session, user.id, course_id)


@router.get("/courses/{course_id}/next", response_model=NextItemOut)
async def adaptive_next(course_id: UUID, user: User = Depends(current_user),
                        session: AsyncSession = Depends(get_session),
                        svc: ls.LearningService = Depends(_svc)):
    return await svc.adaptive_next(session, user.id, course_id)


@router.get("/courses/{course_id}/algorithm", response_model=str)
async def get_algorithm(course_id: UUID, svc: ls.LearningService = Depends(_svc)):
    return await svc.repo.course_algorithm(course_id)


@router.put("/my/courses/{course_id}/algorithm", response_model=str)
async def set_algorithm(course_id: UUID, body: dict, user: User = Depends(current_user),
                        course_svc: CourseService = Depends(get_course_service),
                        svc: ls.LearningService = Depends(_svc)):
    c = await course_svc.courses.get(course_id)
    if c is None or c.owner_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your course")
    algo = body.get("algorithm")
    if algo not in ("bkt", "irt"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown algorithm")
    await svc.repo.set_course_algorithm(course_id, algo)
    return algo
