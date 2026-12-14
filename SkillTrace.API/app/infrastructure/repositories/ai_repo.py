from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ai_provider import FlashcardDraft
from app.infrastructure.db import models as m


class AIRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_deck(self, owner_id: UUID, title: str, source_name: str | None,
                          provider: str, cards: list[FlashcardDraft]) -> m.FlashcardDeck:
        deck = m.FlashcardDeck(owner_id=owner_id, title=title, source_name=source_name,
                              provider=provider)
        self.session.add(deck)
        await self.session.flush()
        for i, c in enumerate(cards):
            self.session.add(m.Flashcard(deck_id=deck.id, front=c.front, back=c.back, order_index=i))
        await self.session.commit()
        await self.session.refresh(deck, ["cards"])
        return deck

    async def list_decks(self, owner_id: UUID) -> list[tuple[m.FlashcardDeck, int]]:
        rows = (await self.session.execute(
            select(m.FlashcardDeck).where(m.FlashcardDeck.owner_id == owner_id)
            .order_by(m.FlashcardDeck.created_at.desc()))).scalars().all()
        out = []
        for d in rows:
            n = int((await self.session.execute(
                select(func.count()).select_from(m.Flashcard)
                .where(m.Flashcard.deck_id == d.id))).scalar_one())
            out.append((d, n))
        return out

    async def get_deck(self, deck_id: UUID) -> m.FlashcardDeck | None:
        return (await self.session.execute(
            select(m.FlashcardDeck).where(m.FlashcardDeck.id == deck_id))).scalar_one_or_none()

    async def delete_deck(self, deck: m.FlashcardDeck) -> None:
        await self.session.delete(deck)
        await self.session.commit()

    async def get_explanation(self, question_id: UUID, chosen_key: str) -> m.QuestionExplanation | None:
        return (await self.session.execute(
            select(m.QuestionExplanation).where(
                m.QuestionExplanation.question_id == question_id,
                m.QuestionExplanation.chosen_key == chosen_key))).scalar_one_or_none()

    async def save_explanation(self, question_id: UUID, chosen_key: str, text: str,
                               provider: str) -> None:
        existing = await self.get_explanation(question_id, chosen_key)
        if existing is None:
            self.session.add(m.QuestionExplanation(question_id=question_id, chosen_key=chosen_key,
                                                   explanation=text, provider=provider))
            await self.session.commit()

    async def question(self, question_id: UUID) -> m.Question | None:
        return (await self.session.execute(
            select(m.Question).where(m.Question.id == question_id))).scalar_one_or_none()

    async def course_of_question(self, question_id: UUID) -> m.Course | None:
        res = await self.session.execute(
            select(m.Course).join(m.Topic, m.Topic.course_id == m.Course.id)
            .join(m.ContentItem, m.ContentItem.topic_id == m.Topic.id)
            .join(m.Question, m.Question.item_id == m.ContentItem.id)
            .where(m.Question.id == question_id))
        return res.scalar_one_or_none()
