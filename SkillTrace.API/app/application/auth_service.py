from __future__ import annotations

from app.core.security import (hash_password, make_access_token,
                               make_refresh_token, verify_password)
from app.domain.entities import User
from app.domain.repositories import UserRepository


class EmailTaken(Exception): ...
class InvalidCredentials(Exception): ...


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    async def register(self, full_name: str, email: str, password: str) -> tuple[User, str, str]:
        if await self.users.get_by_email(email):
            raise EmailTaken()
        user = await self.users.create(email, full_name, hash_password(password), roles=["user"])
        return user, make_access_token(user.email), make_refresh_token(user.email)

    async def login(self, email: str, password: str) -> tuple[User, str, str]:
        found = await self.users.get_auth(email)
        if not found or not verify_password(password, found[1]):
            raise InvalidCredentials()
        user = found[0]
        return user, make_access_token(user.email), make_refresh_token(user.email)

    async def refresh(self, email: str) -> str:
        return make_access_token(email)
