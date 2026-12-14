from __future__ import annotations

from datetime import datetime, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from .config import settings

_ph = PasswordHasher()


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def _make_token(subject: str, kind: str, ttl) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": subject, "type": kind, "iat": now, "exp": now + ttl}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def make_access_token(subject: str) -> str:
    return _make_token(subject, "access", settings.access_ttl)


def make_refresh_token(subject: str) -> str:
    return _make_token(subject, "refresh", settings.refresh_ttl)


def decode_token(token: str, expected_kind: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        if payload.get("type") != expected_kind:
            return None
        return payload.get("sub")
    except Exception:
        return None
