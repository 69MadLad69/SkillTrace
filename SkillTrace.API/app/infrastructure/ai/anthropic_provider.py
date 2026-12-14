from __future__ import annotations

from app.application.ai_provider import (CourseDraft, FlashcardDraft, LessonDraft,
                                         QuestionDraft)
from app.core.config import settings
from .limits import clamp_material
from .offline import OfflineProvider

_CARD_SCHEMA = {
    "type": "object",
    "properties": {"cards": {"type": "array", "items": {
        "type": "object",
        "properties": {"front": {"type": "string"}, "back": {"type": "string"}},
        "required": ["front", "back"]}}},
    "required": ["cards"],
}
_QUIZ_SCHEMA = {
    "type": "object",
    "properties": {"questions": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "stem": {"type": "string"},
            "type": {"type": "string", "enum": ["single", "multiple", "open"]},
            "options": {"type": "array", "items": {
                "type": "object",
                "properties": {"text": {"type": "string"}, "isCorrect": {"type": "boolean"}},
                "required": ["text", "isCorrect"]}},
            "explanation": {"type": "string"}},
        "required": ["stem", "options"]}}},
    "required": ["questions"],
}
_LESSON_SCHEMA = {
    "type": "object",
    "properties": {"title": {"type": "string"}, "content": {"type": "string"}},
    "required": ["title", "content"],
}
_COURSE_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"}, "description": {"type": "string"},
        "category": {"type": "string"},
        "topics": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "lesson": _LESSON_SCHEMA,
                "quiz": _QUIZ_SCHEMA["properties"]["questions"]},
            "required": ["title", "lesson"]}}},
    "required": ["title", "topics"],
}


class AnthropicProvider:
    name = "anthropic"

    def __init__(self):
        self._fallback = OfflineProvider()
        self._client = None

    def _get_client(self):
        if self._client is None:
            from anthropic import AsyncAnthropic
            self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        return self._client

    async def _tool(self, system: str, user: str, schema: dict, tool_name: str,
                    max_tokens: int) -> dict:
        client = self._get_client()
        resp = await client.messages.create(
            model=settings.ai_model,
            max_tokens=min(max_tokens, settings.ai_max_output_tokens),
            system=system,
            tools=[{"name": tool_name, "description": "Return the structured result.",
                    "input_schema": schema}],
            tool_choice={"type": "tool", "name": tool_name},
            messages=[{"role": "user", "content": user}],
        )
        for block in resp.content:
            if getattr(block, "type", None) == "tool_use":
                return block.input
        raise ValueError("no tool_use block in response")

    async def generate_flashcards(self, material, count, language):
        try:
            data = await self._tool(
                system=f"Ти — помічник викладача. Створюй навчальні картки мовою: {language}.",
                user=f"Зроби рівно {count} флеш-карток (питання/термін → відповідь) з матеріалу:\n\n{clamp_material(material)}",
                schema=_CARD_SCHEMA, tool_name="emit_cards", max_tokens=settings.ai_max_output_tokens)
            cards = [FlashcardDraft(**c) for c in data.get("cards", [])][:count]
            return cards or await self._fallback.generate_flashcards(material, count, language)
        except Exception:
            return await self._fallback.generate_flashcards(material, count, language)

    async def generate_quiz(self, material, count, language):
        try:
            data = await self._tool(
                system=(f"Ти — досвідчений викладач. Склади змістовні тестові питання мовою {language} "
                        f"СУВОРО за наданим матеріалом. Для питань type=single — один правильний варіант і "
                        f"рівно 3 правдоподібні, але неправильні дистрактори (реальні за змістом, не "
                        f"'правильний/неправильний'). Додай РІЗНОМАНІТНІСТЬ типів: щонайменше одне питання "
                        f"type=multiple (кілька правильних варіантів, познач усі правильні) АБО type=open "
                        f"(відкрите питання без варіантів). Питання перевіряють розуміння, а не цитування."),
                user=f"Зроби щонайменше {max(count, 3)} тестових питань з матеріалу:\n\n{clamp_material(material)}",
                schema=_QUIZ_SCHEMA, tool_name="emit_quiz", max_tokens=settings.ai_max_output_tokens)
            qs = [QuestionDraft(**q) for q in data.get("questions", [])][:count]
            return qs or await self._fallback.generate_quiz(material, count, language)
        except Exception:
            return await self._fallback.generate_quiz(material, count, language)

    async def generate_lesson(self, material, language):
        try:
            data = await self._tool(
                system=(f"Ти — досвідчений викладач. Напиши ЗМІСТОВНИЙ навчальний конспект мовою {language}: "
                        f"пояснення понять своїми словами, з прикладами. Обсяг — щонайменше 150 слів, "
                        f"структуровано (абзаци або марковані пункти). Спирайся лише на наданий матеріал."),
                user=f"Заголовок і докладний конспект з матеріалу:\n\n{clamp_material(material)}",
                schema=_LESSON_SCHEMA, tool_name="emit_lesson", max_tokens=settings.ai_max_output_tokens)
            return LessonDraft(**data)
        except Exception:
            return await self._fallback.generate_lesson(material, language)

    async def generate_course(self, material, language, max_topics):
        try:
            data = await self._tool(
                system=(f"Ти — методист-експерт. Побудуй повноцінний курс мовою {language} ЛИШЕ за наданим "
                        f"матеріалом. Головне — КОЖНА тема має докладний самодостатній конспект (lesson) "
                        f"щонайменше 150 слів із поясненнями й прикладами, бо тест до теми згодом укладається "
                        f"САМЕ за текстом цього конспекту. Поле quiz можеш лишати порожнім — його згенерують "
                        f"окремо з конспекту. Теми логічно покривають матеріал від простого до складного."),
                user=(f"Зроби курс (назва, короткий опис, категорія) із {max_topics} темами за матеріалом. "
                      f"Пиши докладні, самодостатні конспекти (lesson) — не залишай їх порожніми.\n\n"
                      f"Матеріал:\n\n{clamp_material(material)}"),
                schema=_COURSE_SCHEMA, tool_name="emit_course", max_tokens=settings.ai_max_output_tokens)
            course = CourseDraft(**data)
            course.topics = course.topics[:max_topics]
            return course if course.topics else await self._fallback.generate_course(material, language, max_topics)
        except Exception:
            return await self._fallback.generate_course(material, language, max_topics)

    async def explain_answer(self, stem, options, chosen_ids, correct_ids, language):
        try:
            client = self._get_client()
            by_id = {str(o["id"]): o["text"] for o in options}
            chosen = set(str(i) for i in chosen_ids)
            correct = set(str(i) for i in correct_ids)
            wrong_chosen = [by_id.get(i, "—") for i in chosen if i not in correct]
            missed = [by_id.get(i, "—") for i in correct if i not in chosen]
            all_correct = [by_id.get(i, "—") for i in correct]
            resp = await client.messages.create(
                model=settings.ai_model, max_tokens=500,
                system=(f"Ти — доброзичливий викладач. Мовою {language} поясни стисло й конкретно, "
                        f"звертаючись до студента на «ви». Для КОЖНОГО обраного неправильного варіанта "
                        f"поясни, ЧОМУ саме він НЕ підходить як відповідь на це питання. Якщо студент НЕ "
                        f"обрав котрийсь із правильних варіантів — поясни, ЧОМУ цей пропущений варіант "
                        f"правильно відповідає питанню. Без зайвих вступів."),
                messages=[{"role": "user", "content":
                           f"Питання: {stem}\n"
                           f"Усі правильні варіанти: {', '.join(all_correct) or '—'}\n"
                           f"Обрані студентом НЕПРАВИЛЬНІ варіанти: {', '.join(wrong_chosen) or 'немає'}\n"
                           f"Правильні, які студент НЕ обрав: {', '.join(missed) or 'немає'}\n"
                           f"Поясни по пунктах."}])
            parts = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
            text = "\n".join(parts).strip()
            return text or await self._fallback.explain_answer(stem, options, chosen_ids, correct_ids, language)
        except Exception:
            return await self._fallback.explain_answer(stem, options, chosen_ids, correct_ids, language)

    async def grade_open(self, stem, expected, answer, language):
        try:
            data = await self._tool(
                system=(f"Ти — викладач, що перевіряє відкриту відповідь мовою {language}. Визнач, чи "
                        f"відповідь студента по суті правильна й достатня для цього питання. Поверни "
                        f"correct (булеве) та feedback (1–2 речення: що правильно, чого бракує)."),
                user=(f"Питання: {stem}\n"
                      f"Орієнтир правильної відповіді: {expected or '(не задано — оцінюй за змістом питання)'}\n"
                      f"Відповідь студента: {answer}"),
                schema={"type": "object",
                        "properties": {"correct": {"type": "boolean"}, "feedback": {"type": "string"}},
                        "required": ["correct", "feedback"]},
                tool_name="grade", max_tokens=400)
            return bool(data.get("correct")), str(data.get("feedback") or "")
        except Exception:
            return await self._fallback.grade_open(stem, expected, answer, language)
