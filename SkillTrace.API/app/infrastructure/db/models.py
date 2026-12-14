from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (Boolean, DateTime, Enum, ForeignKey, Index, Integer,
                        Numeric, String, Text, UniqueConstraint, func, text)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from .types import GUID

VISIBILITY = Enum("public", "private", name="course_visibility", native_enum=False)
ENROLL_STATUS = Enum("active", "completed", "dropped", name="enrollment_status", native_enum=False)


def _uuid() -> uuid.UUID:
    return uuid.uuid4()


class User(Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    roles: Mapped[list["Role"]] = relationship(secondary="user_roles", lazy="selectin")


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    owner_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(String(200))
    category: Mapped[str | None] = mapped_column(Text)
    visibility: Mapped[str] = mapped_column(VISIBILITY, default="public", nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ai_explanations: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    owner: Mapped["User"] = relationship(lazy="selectin")
    tags: Mapped[list["Tag"]] = relationship(secondary="course_tags", lazy="selectin")


class Tag(Base):
    __tablename__ = "tags"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)


class CourseTag(Base):
    __tablename__ = "course_tags"
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)


class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "course_id", name="uq_enrollment"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(ENROLL_STATUS, default="active", nullable=False)
    enrolled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


from sqlalchemy import JSON

ITEM_TYPE = Enum("lesson", "quiz", "file", "video", name="item_type", native_enum=False)
QUESTION_TYPE = Enum("single", "multiple", "open", name="question_type2", native_enum=False)
KT_ALGO = Enum("bkt", "irt", "dkt", name="kt_algorithm", native_enum=False)


class Topic(Base):
    __tablename__ = "topics"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    items: Mapped[list["ContentItem"]] = relationship(
        back_populates="topic", lazy="selectin", order_by="ContentItem.order_index",
        cascade="all, delete-orphan")


class ContentItem(Base):
    __tablename__ = "content_items"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    topic_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(ITEM_TYPE, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content: Mapped[str | None] = mapped_column(Text)
    media_url: Mapped[str | None] = mapped_column(Text)
    filename: Mapped[str | None] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    topic: Mapped["Topic"] = relationship(back_populates="items")
    questions: Mapped[list["Question"]] = relationship(
        back_populates="item", lazy="selectin", order_by="Question.order_index",
        cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    item_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("content_items.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(QUESTION_TYPE, default="single", nullable=False)
    stem: Mapped[str] = mapped_column(Text, default="", nullable=False)
    answer: Mapped[str | None] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    item: Mapped["ContentItem"] = relationship(back_populates="questions")
    options: Mapped[list["QuestionOption"]] = relationship(
        back_populates="question", lazy="selectin", order_by="QuestionOption.order_index",
        cascade="all, delete-orphan")


class QuestionOption(Base):
    __tablename__ = "question_options"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    question_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    question: Mapped["Question"] = relationship(back_populates="options")


class QuestionAttempt(Base):
    __tablename__ = "question_attempts"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    skill_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ItemCompletion(Base):
    __tablename__ = "item_completions"
    __table_args__ = (UniqueConstraint("student_id", "item_id", name="uq_item_completion"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    item_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("content_items.id", ondelete="CASCADE"), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class StudentKnowledgeState(Base):
    __tablename__ = "student_knowledge_state"
    __table_args__ = (UniqueConstraint("student_id", "skill_id", "algorithm", name="uq_knowledge"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    skill_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    algorithm: Mapped[str] = mapped_column(KT_ALGO, nullable=False)
    mastery_probability: Mapped[float] = mapped_column(Numeric(6, 5), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class EngineState(Base):
    __tablename__ = "engine_states"
    __table_args__ = (UniqueConstraint("student_id", "algorithm", name="uq_engine_state"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    algorithm: Mapped[str] = mapped_column(KT_ALGO, nullable=False)
    state: Mapped[dict] = mapped_column(JSON, default=dict)


class CourseAlgorithm(Base):
    __tablename__ = "course_algorithms"
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True)
    algorithm: Mapped[str] = mapped_column(KT_ALGO, default="bkt", nullable=False)


class CourseInvitation(Base):
    __tablename__ = "course_invitations"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CourseRating(Base):
    __tablename__ = "course_ratings"
    __table_args__ = (UniqueConstraint("course_id", "user_id", name="uq_course_rating"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stars: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, default="", nullable=False)
    progress_at_review: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship(lazy="selectin")


class CourseMember(Base):
    __tablename__ = "course_members"
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Group(Base):
    __tablename__ = "groups"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    owner_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    owner: Mapped["User"] = relationship(lazy="selectin")


class GroupMember(Base):
    __tablename__ = "group_members"
    group_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(lazy="selectin")


class GroupCourseAssignment(Base):
    __tablename__ = "group_course_assignments"
    __table_args__ = (
        Index("group_assign_wide", "group_id", "course_id", unique=True,
              postgresql_where=text("user_id IS NULL"), sqlite_where=text("user_id IS NULL")),
        Index("group_assign_member", "group_id", "course_id", "user_id", unique=True,
              postgresql_where=text("user_id IS NOT NULL"), sqlite_where=text("user_id IS NOT NULL")),
    )
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    group_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID | None] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"))
    hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FlashcardDeck(Base):
    __tablename__ = "flashcard_decks"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    owner_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    source_name: Mapped[str | None] = mapped_column(Text)
    provider: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    cards: Mapped[list["Flashcard"]] = relationship(
        back_populates="deck", lazy="selectin", order_by="Flashcard.order_index",
        cascade="all, delete-orphan")


class Flashcard(Base):
    __tablename__ = "flashcards"
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    deck_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("flashcard_decks.id", ondelete="CASCADE"), nullable=False)
    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    deck: Mapped["FlashcardDeck"] = relationship(back_populates="cards")


class QuestionExplanation(Base):
    __tablename__ = "question_explanations"
    __table_args__ = (UniqueConstraint("question_id", "chosen_key", name="uq_explanation"),)
    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=_uuid)
    question_id: Mapped[uuid.UUID] = mapped_column(GUID, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    chosen_key: Mapped[str] = mapped_column(String(64), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    provider: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
