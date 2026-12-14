from __future__ import annotations

import hashlib
from uuid import UUID

from app.application.ai_provider import (AIProvider, OptionDraft, QuestionDraft,
                                         CourseDraft, LessonDraft, TopicDraft)
from app.application.dto import (AICourseOut, AILessonOut, AIOptionOut, AIQuestionOut,
                                 AITopicOut, DeckOut, DeckSummaryOut, ExplainOut,
                                 FlashcardOut)
from app.core.config import settings
from app.infrastructure.ai import get_provider
from app.infrastructure.ai.extract import UnsupportedFile, extract_text
from app.infrastructure.ai.limits import clamp_material
from app.infrastructure.ai.offline import OfflineProvider
from app.infrastructure.repositories.ai_repo import AIRepository

MIN_QUESTIONS = 3
MIN_OPTIONS = 4
MIN_LESSON_CHARS = 200


class EmptyMaterial(Exception): ...
class BadFile(Exception): ...
class NotFound(Exception): ...
class ExplanationsDisabled(Exception): ...


def _fix_question(q: QuestionDraft) -> QuestionDraft:
    if q.type == "open":
        return QuestionDraft(stem=q.stem.strip() or "Поясніть своїми словами ключову ідею теми.",
                             type="open", options=[], explanation=q.explanation)
    opts = [OptionDraft(text=(o.text or "").strip() or "—", isCorrect=bool(o.isCorrect))
            for o in q.options if (o.text or "").strip()]
    if not opts:
        opts = [OptionDraft(text="Правильна відповідь", isCorrect=True)]
    correct = [o for o in opts if o.isCorrect]
    if not correct:
        opts[0].isCorrect = True
    elif q.type != "multiple" and len(correct) > 1:
        seen = False
        for o in opts:
            if o.isCorrect and not seen:
                seen = True
            else:
                o.isCorrect = False
    i = 1
    while len(opts) < MIN_OPTIONS:
        opts.append(OptionDraft(text=f"Інший варіант {i}", isCorrect=False))
        i += 1
    return QuestionDraft(stem=q.stem.strip() or "Питання за матеріалом теми",
                         type=q.type if q.type in ("single", "multiple") else "single",
                         options=opts, explanation=q.explanation)


async def _ensure_questions(provider: AIProvider, offline: OfflineProvider, qs: list[QuestionDraft],
                            material: str, language: str, want: int) -> list[QuestionDraft]:
    want = max(want, MIN_QUESTIONS)
    fixed = [_fix_question(q) for q in qs if q.stem]
    if len(fixed) < want:
        extra = await offline.generate_quiz(material, want - len(fixed), language)
        have = {q.stem for q in fixed}
        for e in extra:
            if e.stem not in have:
                fixed.append(_fix_question(e)); have.add(e.stem)
    if not any(q.type in ("multiple", "open") for q in fixed):
        fixed.append(offline.open_question(material))
    return fixed


def _deck_out(deck, count: int, with_cards: bool) -> DeckOut | DeckSummaryOut:
    base = dict(id=str(deck.id), title=deck.title, sourceName=deck.source_name,
                provider=deck.provider, cardCount=count,
                createdAt=deck.created_at.isoformat() if deck.created_at else "")
    if with_cards:
        return DeckOut(**base, cards=[FlashcardOut(id=str(c.id), front=c.front, back=c.back)
                                      for c in deck.cards])
    return DeckSummaryOut(**base)


def _q_out(q) -> AIQuestionOut:
    return AIQuestionOut(stem=q.stem, type=q.type,
                         options=[AIOptionOut(text=o.text, isCorrect=o.isCorrect) for o in q.options],
                         explanation=q.explanation)


class AIService:
    def __init__(self, repo: AIRepository, provider: AIProvider | None = None):
        self.repo = repo
        self.provider = provider or get_provider()
        self.offline = OfflineProvider()

    def _material(self, text: str, file_name: str | None, file_bytes: bytes | None) -> str:
        if file_bytes:
            try:
                return extract_text(file_name or "file", file_bytes)
            except UnsupportedFile as e:
                raise BadFile(str(e))
        text = clamp_material(text or "")
        if len(text.strip()) < 10:
            raise EmptyMaterial()
        return text

    async def flashcards(self, owner_id: UUID, text, file_name, file_bytes, count, language) -> DeckOut:
        material = self._material(text, file_name, file_bytes)
        cards = await self.provider.generate_flashcards(material, min(max(count, 1), 50), language)
        title = (file_name or "Згенерована колода").rsplit(".", 1)[0][:80]
        deck = await self.repo.create_deck(owner_id, title, file_name, self.provider.name, cards)
        count_n = len(deck.cards)
        return _deck_out(deck, count_n, with_cards=True)

    async def quiz(self, text, file_name, file_bytes, count, language) -> list[AIQuestionOut]:
        material = self._material(text, file_name, file_bytes)
        want = min(max(count, MIN_QUESTIONS), 30)
        qs = await self.provider.generate_quiz(material, want, language)
        qs = await _ensure_questions(self.provider, self.offline, qs, material, language, want)
        return [_q_out(q) for q in qs]

    async def lesson(self, text, file_name, file_bytes, language) -> AILessonOut:
        material = self._material(text, file_name, file_bytes)
        d = await self.provider.generate_lesson(material, language)
        if len((d.content or "").strip()) < MIN_LESSON_CHARS:
            d = await self.offline.generate_lesson(material, language)
        return AILessonOut(title=d.title or "Конспект", content=d.content)

    async def course(self, text, file_name, file_bytes, language, max_topics) -> AICourseOut:
        material = self._material(text, file_name, file_bytes)
        d = await self.provider.generate_course(material, language, min(max(max_topics, 1), 10))
        topics: list[AITopicOut] = []
        for t in d.topics:
            lesson_text = (t.lesson.content or "").strip() if t.lesson else ""
            if len(lesson_text) < MIN_LESSON_CHARS:
                filled = await self.offline.generate_lesson(lesson_text or t.title or material, language)
                lesson = AILessonOut(title=(t.lesson.title if t.lesson else "") or t.title or filled.title,
                                     content=filled.content if len(lesson_text) < MIN_LESSON_CHARS else lesson_text)
            else:
                lesson = AILessonOut(title=t.lesson.title or t.title, content=lesson_text)
            quiz_src = await self.provider.generate_quiz(lesson.content, MIN_QUESTIONS + 1, language)
            qs = await _ensure_questions(self.provider, self.offline, quiz_src,
                                         lesson.content, language, MIN_QUESTIONS)
            topics.append(AITopicOut(title=t.title or lesson.title,
                                     lesson=lesson, quiz=[_q_out(q) for q in qs]))
        if not topics:
            fb = await self.offline.generate_course(material, language, min(max(max_topics, 1), 10))
            for t in fb.topics:
                qs = await _ensure_questions(self.provider, self.offline, t.quiz, t.lesson.content, language, MIN_QUESTIONS)
                topics.append(AITopicOut(title=t.title,
                                         lesson=AILessonOut(title=t.lesson.title, content=t.lesson.content),
                                         quiz=[_q_out(q) for q in qs]))
        return AICourseOut(title=d.title or "Згенерований курс",
                           description=d.description or "Курс, згенерований із наданого матеріалу.",
                           category=d.category or "Інше", topics=topics)

    async def list_decks(self, owner_id: UUID) -> list[DeckSummaryOut]:
        return [_deck_out(d, n, with_cards=False) for d, n in await self.repo.list_decks(owner_id)]

    async def get_deck(self, owner_id: UUID, deck_id: UUID) -> DeckOut:
        deck = await self.repo.get_deck(deck_id)
        if deck is None or deck.owner_id != owner_id:
            raise NotFound()
        return _deck_out(deck, len(deck.cards), with_cards=True)

    async def delete_deck(self, owner_id: UUID, deck_id: UUID) -> None:
        deck = await self.repo.get_deck(deck_id)
        if deck is None or deck.owner_id != owner_id:
            raise NotFound()
        await self.repo.delete_deck(deck)

    async def explain(self, question_id: UUID, chosen_ids: list[str], language: str = "uk") -> ExplainOut:
        q = await self.repo.question(question_id)
        if q is None:
            raise NotFound()
        course = await self.repo.course_of_question(question_id)
        if course is None or not course.ai_explanations:
            raise ExplanationsDisabled()
        key = hashlib.sha256(",".join(sorted(chosen_ids)).encode("utf-8")).hexdigest()[:64]
        cached = await self.repo.get_explanation(question_id, key)
        if cached is not None:
            return ExplainOut(explanation=cached.explanation, provider=cached.provider or "offline")
        options = [{"id": str(o.id), "text": o.text, "isCorrect": o.is_correct} for o in q.options]
        correct_ids = [str(o.id) for o in q.options if o.is_correct]
        text = await self.provider.explain_answer(q.stem, options, chosen_ids, correct_ids, language)
        await self.repo.save_explanation(question_id, key, text, self.provider.name)
        return ExplainOut(explanation=text, provider=self.provider.name)
