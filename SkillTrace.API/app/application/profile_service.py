from __future__ import annotations

from uuid import UUID

from app.application.dto import HistoryItemOut, PublicUser, UserStatsOut
from app.core.security import hash_password, verify_password
from app.domain.entities import User
from app.infrastructure.repositories.profile_repo import ProfileRepository
from app.infrastructure.repositories.user_repo import SqlUserRepository


class InvalidPassword(Exception): ...
class PasswordTooShort(Exception): ...
class EmailTaken(Exception): ...


class ProfileService:
    def __init__(self, repo: ProfileRepository, users: SqlUserRepository):
        self.repo = repo
        self.users = users

    async def update_profile(self, user: User, full_name: str | None, email: str | None) -> User:
        updated = user
        if full_name is not None and full_name.strip():
            updated = await self.users.set_full_name(user.id, full_name.strip())
        if email is not None:
            new_email = email.strip().lower()
            if new_email and new_email != user.email.lower():
                if await self.users.email_taken(new_email, user.id):
                    raise EmailTaken()
                updated = await self.users.set_email(user.id, new_email)
        return updated

    async def change_password(self, user: User, current: str, new: str) -> None:
        found = await self.users.get_auth(user.email)
        if not found or not verify_password(current, found[1]):
            raise InvalidPassword()
        if len(new) < 8:
            raise PasswordTooShort()
        await self.users.set_password(user.id, hash_password(new))

    async def stats(self, user: User) -> UserStatsOut:
        courses = await self.repo.enrolled_courses(user.id)
        masteries: list[float] = []
        for cid, algo in courses:
            tids = await self.repo.course_topic_ids(cid)
            avg = await self.repo.avg_mastery(user.id, tids, algo)
            if avg is not None:
                masteries.append(avg)
        average = round(sum(masteries) / len(masteries) * 100) if masteries else 0
        return UserStatsOut(
            coursesEnrolled=await self.repo.enrolled_count(user.id),
            lessonsCompleted=await self.repo.completed_by_type(user.id, "lesson"),
            quizzesPassed=await self.repo.completed_by_type(user.id, "quiz"),
            averageMastery=average,
            activeDays=await self.repo.active_days(user.id),
        )

    async def history(self, user: User) -> list[HistoryItemOut]:
        out: list[HistoryItemOut] = []
        for cid, item_id, itype, title, course_title, completed_at in (await self.repo.history(user.id))[:15]:
            kind = "quiz" if itype == "quiz" else "lesson"
            score = await self.repo.quiz_score(user.id, item_id) if kind == "quiz" else None
            out.append(HistoryItemOut(
                id=str(cid), kind=kind, title=title, courseTitle=course_title,
                score=score, completedAt=completed_at.date().isoformat() if completed_at else ""))
        return out
