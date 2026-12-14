from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, Field


class FlashcardDraft(BaseModel):
    front: str
    back: str


class OptionDraft(BaseModel):
    text: str
    isCorrect: bool = False


class QuestionDraft(BaseModel):
    stem: str
    type: str = "single"
    options: list[OptionDraft] = Field(default_factory=list)
    explanation: str | None = None


class LessonDraft(BaseModel):
    title: str
    content: str


class TopicDraft(BaseModel):
    title: str
    lesson: LessonDraft
    quiz: list[QuestionDraft] = Field(default_factory=list)


class CourseDraft(BaseModel):
    title: str
    description: str = ""
    category: str = "Інше"
    topics: list[TopicDraft] = Field(default_factory=list)


class AIProvider(Protocol):
    name: str

    async def generate_flashcards(self, material: str, count: int, language: str) -> list[FlashcardDraft]: ...

    async def generate_quiz(self, material: str, count: int, language: str) -> list[QuestionDraft]: ...

    async def generate_lesson(self, material: str, language: str) -> LessonDraft: ...

    async def generate_course(self, material: str, language: str, max_topics: int) -> CourseDraft: ...

    async def explain_answer(self, stem: str, options: list[dict], chosen_ids: list[str],
                             correct_ids: list[str], language: str) -> str: ...

    async def grade_open(self, stem: str, expected: str | None, answer: str,
                         language: str) -> tuple[bool, str]: ...
