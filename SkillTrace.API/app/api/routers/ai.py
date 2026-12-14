from __future__ import annotations

from uuid import UUID

from fastapi import (APIRouter, Depends, File, Form, HTTPException, UploadFile,
                     status)
from sqlalchemy.ext.asyncio import AsyncSession

from app.application import ai_service as ais
from app.application.dto import (AICourseOut, AILessonOut, AIQuestionOut, AIStatusOut,
                                 DeckOut, DeckSummaryOut, ExplainBody, ExplainOut)
from app.api.deps import current_user, get_session
from app.core.config import settings
from app.domain.entities import User
from app.infrastructure.repositories.ai_repo import AIRepository

router = APIRouter(tags=["ai"])


def _svc(session: AsyncSession = Depends(get_session)) -> ais.AIService:
    return ais.AIService(AIRepository(session))


async def _read(file: UploadFile | None) -> tuple[str | None, bytes | None]:
    if file is None:
        return None, None
    return file.filename, await file.read()


def _material_error(e: Exception):
    if isinstance(e, ais.EmptyMaterial):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Надайте текст або файл із матеріалом")
    if isinstance(e, ais.BadFile):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(e))
    raise e


@router.get("/ai/status", response_model=AIStatusOut)
async def ai_status():
    return AIStatusOut(provider=settings.ai_provider_name, model=settings.ai_model,
                       maxInputTokens=settings.ai_max_input_tokens,
                       maxOutputTokens=settings.ai_max_output_tokens)


@router.post("/ai/flashcards", response_model=DeckOut, status_code=status.HTTP_201_CREATED)
async def gen_flashcards(text: str = Form(""), count: int = Form(10), language: str = Form("uk"),
                         file: UploadFile | None = File(None),
                         user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    name, data = await _read(file)
    try:
        return await svc.flashcards(user.id, text, name, data, count, language)
    except (ais.EmptyMaterial, ais.BadFile) as e:
        _material_error(e)


@router.post("/ai/quiz", response_model=list[AIQuestionOut])
async def gen_quiz(text: str = Form(""), count: int = Form(5), language: str = Form("uk"),
                   file: UploadFile | None = File(None),
                   user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    name, data = await _read(file)
    try:
        return await svc.quiz(text, name, data, count, language)
    except (ais.EmptyMaterial, ais.BadFile) as e:
        _material_error(e)


@router.post("/ai/lesson", response_model=AILessonOut)
async def gen_lesson(text: str = Form(""), language: str = Form("uk"),
                     file: UploadFile | None = File(None),
                     user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    name, data = await _read(file)
    try:
        return await svc.lesson(text, name, data, language)
    except (ais.EmptyMaterial, ais.BadFile) as e:
        _material_error(e)


@router.post("/ai/course", response_model=AICourseOut)
async def gen_course(text: str = Form(""), language: str = Form("uk"), maxTopics: int = Form(5),
                     file: UploadFile | None = File(None),
                     user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    name, data = await _read(file)
    try:
        return await svc.course(text, name, data, language, maxTopics)
    except (ais.EmptyMaterial, ais.BadFile) as e:
        _material_error(e)


@router.get("/me/decks", response_model=list[DeckSummaryOut])
async def my_decks(user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    return await svc.list_decks(user.id)


@router.get("/decks/{deck_id}", response_model=DeckOut)
async def get_deck(deck_id: UUID, user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    try:
        return await svc.get_deck(user.id, deck_id)
    except ais.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Колоду не знайдено")


@router.delete("/decks/{deck_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deck(deck_id: UUID, user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    try:
        await svc.delete_deck(user.id, deck_id)
    except ais.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Колоду не знайдено")


@router.post("/courses/{course_id}/questions/{question_id}/explain", response_model=ExplainOut)
async def explain(course_id: UUID, question_id: UUID, body: ExplainBody,
                  user: User = Depends(current_user), svc: ais.AIService = Depends(_svc)):
    try:
        return await svc.explain(question_id, body.chosen)
    except ais.NotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Питання не знайдено")
    except ais.ExplanationsDisabled:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "ШІ-пояснення вимкнені для цього курсу")
