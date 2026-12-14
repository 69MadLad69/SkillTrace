from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth_service import AuthService
from app.application.course_service import CourseService
from app.core.database import get_session
from app.core.security import decode_token
from app.domain.entities import User
from app.infrastructure.repositories.course_repo import SqlCourseRepository
from app.infrastructure.repositories.user_repo import SqlUserRepository

_bearer = HTTPBearer(auto_error=False)


def get_user_repo(session: AsyncSession = Depends(get_session)) -> SqlUserRepository:
    return SqlUserRepository(session)


def get_course_repo(session: AsyncSession = Depends(get_session)) -> SqlCourseRepository:
    return SqlCourseRepository(session)


def get_auth_service(repo: SqlUserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(repo)


def get_course_service(repo: SqlCourseRepository = Depends(get_course_repo)) -> CourseService:
    return CourseService(repo)


async def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: SqlUserRepository = Depends(get_user_repo),
) -> User:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    email = decode_token(creds.credentials, "access")
    if not email:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = await repo.get_by_email(email)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return user


async def optional_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: SqlUserRepository = Depends(get_user_repo),
) -> User | None:
    if creds is None:
        return None
    email = decode_token(creds.credentials, "access")
    if not email:
        return None
    return await repo.get_by_email(email)
