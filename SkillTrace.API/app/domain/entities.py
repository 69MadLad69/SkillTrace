from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID


@dataclass
class User:
    id: UUID
    email: str
    full_name: str
    roles: list[str] = field(default_factory=list)


@dataclass
class Course:
    id: UUID
    owner_id: UUID
    owner_name: str
    title: str
    description: str
    category: str
    visibility: str
    is_published: bool
    tags: list[str] = field(default_factory=list)
    lesson_count: int = 0
    enrolled_count: int = 0
    rating: float = 0.0
    rating_count: int = 0
    created_at: str = ""
