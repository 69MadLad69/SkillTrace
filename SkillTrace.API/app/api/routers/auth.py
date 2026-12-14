from __future__ import annotations

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth_service import (AuthService, EmailTaken,
                                          InvalidCredentials)
from app.application.profile_service import (EmailTaken as ProfileEmailTaken,
                                             InvalidPassword, PasswordTooShort,
                                             ProfileService)
from app.application.dto import (AccessToken, ChangePasswordBody, LoginBody,
                                 PublicUser, RegisterBody, TokenUser,
                                 UpdateProfileBody)
from app.api.deps import current_user, get_auth_service, get_session
from app.core.config import settings
from app.core.security import decode_token, make_refresh_token
from app.domain.entities import User
from app.infrastructure.repositories.profile_repo import ProfileRepository
from app.infrastructure.repositories.user_repo import SqlUserRepository

router = APIRouter(prefix="/auth", tags=["auth"])
REFRESH_COOKIE = "refresh_token"


def _public(u: User) -> PublicUser:
    return PublicUser(id=str(u.id), email=u.email, fullName=u.full_name, roles=u.roles)


def _set_refresh_cookie(resp: Response, email: str) -> None:
    resp.set_cookie(REFRESH_COOKIE, make_refresh_token(email), httponly=True,
                    secure=settings.is_production, samesite="lax", path="/",
                    max_age=int(settings.refresh_ttl.total_seconds()))


@router.post("/register", response_model=TokenUser)
async def register(body: RegisterBody, response: Response,
                   svc: AuthService = Depends(get_auth_service)) -> TokenUser:
    try:
        user, access, _refresh = await svc.register(body.fullName, body.email, body.password)
    except EmailTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    _set_refresh_cookie(response, user.email)
    return TokenUser(accessToken=access, user=_public(user))


@router.post("/login", response_model=TokenUser)
async def login(body: LoginBody, response: Response,
                svc: AuthService = Depends(get_auth_service)) -> TokenUser:
    try:
        user, access, _refresh = await svc.login(body.email, body.password)
    except InvalidCredentials:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    _set_refresh_cookie(response, user.email)
    return TokenUser(accessToken=access, user=_public(user))


@router.post("/refresh", response_model=AccessToken)
async def refresh(response: Response, refresh_token: str | None = Cookie(default=None),
                  svc: AuthService = Depends(get_auth_service)):
    email = decode_token(refresh_token or "", "refresh")
    if not email:
        resp = JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED,
                            content={"detail": "Invalid refresh token"})
        resp.delete_cookie(REFRESH_COOKIE, path="/")
        return resp
    return AccessToken(accessToken=await svc.refresh(email))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path="/")


@router.get("/me", response_model=PublicUser)
async def me(user: User = Depends(current_user)) -> PublicUser:
    return _public(user)


def _profile_svc(session: AsyncSession = Depends(get_session)) -> ProfileService:
    return ProfileService(ProfileRepository(session), SqlUserRepository(session))


@router.patch("/me", response_model=PublicUser)
async def update_me(body: UpdateProfileBody, response: Response, user: User = Depends(current_user),
                    svc: ProfileService = Depends(_profile_svc)) -> PublicUser:
    try:
        updated = await svc.update_profile(user, body.fullName, body.email)
    except ProfileEmailTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ця пошта вже використовується")
    if updated.email != user.email:
        _set_refresh_cookie(response, updated.email)
    return _public(updated)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(body: ChangePasswordBody, user: User = Depends(current_user),
                          svc: ProfileService = Depends(_profile_svc)) -> None:
    try:
        await svc.change_password(user, body.currentPassword, body.newPassword)
    except InvalidPassword:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Поточний пароль неправильний")
    except PasswordTooShort:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Пароль закороткий")
