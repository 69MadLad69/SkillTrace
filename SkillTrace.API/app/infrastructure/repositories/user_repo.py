from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import User
from app.infrastructure.db import models as m


def _to_entity(row: m.User) -> User:
    return User(id=row.id, email=row.email, full_name=row.full_name,
                roles=[r.name for r in row.roles])


class SqlUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        row = await self._row(email)
        return _to_entity(row) if row else None

    async def get_auth(self, email: str):
        row = await self._row(email)
        return (_to_entity(row), row.password_hash) if row else None

    async def _row(self, email: str) -> m.User | None:
        res = await self.session.execute(
            select(m.User).where(m.User.email == email.lower())
        )
        return res.scalar_one_or_none()

    async def create(self, email: str, full_name: str, password_hash: str,
                     roles: list[str]) -> User:
        user = m.User(email=email.lower(), full_name=full_name, password_hash=password_hash)
        for name in roles:
            res = await self.session.execute(select(m.Role).where(m.Role.name == name))
            role = res.scalar_one_or_none()
            if role is None:
                role = m.Role(name=name)
                self.session.add(role)
                await self.session.flush()
            user.roles.append(role)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user, ["roles"])
        return _to_entity(user)

    async def set_full_name(self, user_id, full_name: str) -> User:
        row = (await self.session.execute(
            select(m.User).where(m.User.id == user_id))).scalar_one()
        row.full_name = full_name
        await self.session.commit()
        await self.session.refresh(row, ["roles"])
        return _to_entity(row)

    async def set_password(self, user_id, password_hash: str) -> None:
        row = (await self.session.execute(
            select(m.User).where(m.User.id == user_id))).scalar_one()
        row.password_hash = password_hash
        await self.session.commit()

    async def email_taken(self, email: str, exclude_user_id) -> bool:
        res = await self.session.execute(
            select(m.User).where(m.User.email == email.lower(), m.User.id != exclude_user_id))
        return res.scalar_one_or_none() is not None

    async def set_email(self, user_id, email: str) -> User:
        row = (await self.session.execute(
            select(m.User).where(m.User.id == user_id))).scalar_one()
        row.email = email.lower()
        await self.session.commit()
        await self.session.refresh(row, ["roles"])
        return _to_entity(row)
