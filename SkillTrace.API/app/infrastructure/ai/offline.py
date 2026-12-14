from __future__ import annotations

import hashlib
import re

from app.application.ai_provider import (CourseDraft, FlashcardDraft, LessonDraft,
                                         OptionDraft, QuestionDraft, TopicDraft)

_SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+")
_DEF_PATTERNS = [
    re.compile(r"^\s*(.{3,60}?)\s+[—–-]\s+(.{3,})$"),
    re.compile(r"^\s*(.{3,60}?)\s*:\s+(.{3,})$"),
    re.compile(r"^\s*(.{3,60}?)\s+—?\s*це\s+(.{3,})$", re.IGNORECASE),
    re.compile(r"^\s*(.{3,60}?)\s+is\s+(.{3,})$", re.IGNORECASE),
]
_STOP = {"the", "and", "для", "або", "що", "це", "the", "a", "an", "of", "to",
         "які", "який", "яка", "при", "над", "під", "the", "in", "on", "is", "are"}


def _sentences(text: str) -> list[str]:
    out: list[str] = []
    for raw in _SENT_SPLIT.split((text or "").strip()):
        s = raw.strip()
        if len(s) >= 20:
            out.append(s)
    return out


def _lines(text: str) -> list[str]:
    return [ln.strip() for ln in (text or "").splitlines() if ln.strip()]


def _terms(text: str, limit: int = 60) -> list[str]:
    words = re.findall(r"[A-Za-zА-Яа-яІіЇїЄєҐґ'ʼ-]{5,}", text or "")
    freq: dict[str, int] = {}
    for w in words:
        wl = w.lower()
        if wl in _STOP:
            continue
        freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq, key=lambda w: (-len(w), -freq[w], w.lower()))
    seen, out = set(), []
    for w in ranked:
        k = w.lower()
        if k not in seen:
            seen.add(k)
            out.append(w)
        if len(out) >= limit:
            break
    return out


def _pairs(text: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for ln in _lines(text):
        for pat in _DEF_PATTERNS:
            m = pat.match(ln)
            if m:
                term, definition = m.group(1).strip(" .;"), m.group(2).strip()
                if 2 <= len(term) <= 60 and len(definition) >= 3:
                    pairs.append((term, definition))
                break
    return pairs


def _title_from(text: str, fallback: str) -> str:
    for ln in _lines(text):
        if 3 <= len(ln) <= 80:
            return ln.rstrip(".")
    t = _terms(text, 1)
    return t[0] if t else fallback


class OfflineProvider:
    name = "offline"

    async def generate_flashcards(self, material: str, count: int, language: str) -> list[FlashcardDraft]:
        cards: list[FlashcardDraft] = []
        for term, definition in _pairs(material):
            cards.append(FlashcardDraft(front=term, back=definition))
            if len(cards) >= count:
                return cards
        terms = _terms(material)
        for sent in _sentences(material):
            tgt = next((t for t in terms if t in sent), None)
            if not tgt:
                continue
            front = sent.replace(tgt, "_____", 1)
            cards.append(FlashcardDraft(front=f"Заповніть пропуск: {front}", back=tgt))
            if len(cards) >= count:
                break
        if not cards and terms:
            for t in terms[:count]:
                cards.append(FlashcardDraft(front=f"Поясніть поняття: {t}", back=t))
        return cards[:count]

    async def generate_quiz(self, material: str, count: int, language: str) -> list[QuestionDraft]:
        terms = _terms(material)
        pool = terms[:] or ["варіант A", "варіант B", "варіант C", "варіант D"]
        questions: list[QuestionDraft] = []

        def distractors(correct: str, k: int = 3) -> list[str]:
            ds = [t for t in pool if t.lower() != correct.lower()][:k]
            while len(ds) < k:
                ds.append(f"інше ({len(ds)+1})")
            return ds

        for term, definition in _pairs(material):
            opts = [OptionDraft(text=term, isCorrect=True)] + \
                   [OptionDraft(text=d) for d in distractors(term)]
            questions.append(QuestionDraft(
                stem=f"Що відповідає визначенню: «{definition[:160]}»?",
                type="single", options=_shuffle(opts, term)))
            if len(questions) >= count:
                return questions

        for sent in _sentences(material):
            tgt = next((t for t in terms if t in sent), None)
            if not tgt:
                continue
            opts = [OptionDraft(text=tgt, isCorrect=True)] + \
                   [OptionDraft(text=d) for d in distractors(tgt)]
            questions.append(QuestionDraft(
                stem=f"Заповніть пропуск: {sent.replace(tgt, '_____', 1)}",
                type="single", options=_shuffle(opts, tgt)))
            if len(questions) >= count:
                break
        return questions[:count]

    def open_question(self, material: str) -> QuestionDraft:
        terms = _terms(material, 3)
        focus = (", ".join(terms)) if terms else "цієї теми"
        return QuestionDraft(
            stem=f"Поясніть своїми словами ключові поняття теми ({focus}) та як вони повʼязані.",
            type="open", options=[],
            explanation="Відкрите питання: оцініть повноту й правильність пояснення.")

    async def generate_lesson(self, material: str, language: str) -> LessonDraft:
        sents = _sentences(material)
        title = _title_from(material, "Конспект")
        body_sents = sents[:12] if sents else [material.strip()[:400]]
        paragraphs = []
        for i in range(0, len(body_sents), 3):
            paragraphs.append(" ".join(body_sents[i:i + 3]))
        key_terms = _terms(material, 8)
        parts = ["\n\n".join(paragraphs)]
        if key_terms:
            parts.append("**Ключові поняття:** " + ", ".join(key_terms))
        return LessonDraft(title=title, content="\n\n".join(p for p in parts if p).strip())

    async def generate_course(self, material: str, language: str, max_topics: int) -> CourseDraft:
        blocks = [b.strip() for b in re.split(r"\n\s*\n", material or "") if b.strip()]
        if len(blocks) < 2:
            sents = _sentences(material)
            size = max(1, len(sents) // max(1, min(max_topics, 5)))
            blocks = [" ".join(sents[i:i + size]) for i in range(0, len(sents), size)] or [material]
        topics: list[TopicDraft] = []
        for blk in blocks[:max_topics]:
            lesson = await self.generate_lesson(blk, language)
            quiz = await self.generate_quiz(blk, 3, language)
            topics.append(TopicDraft(title=_title_from(blk, f"Тема {len(topics)+1}"),
                                     lesson=lesson, quiz=quiz))
        return CourseDraft(
            title=_title_from(material, "Згенерований курс"),
            description="Курс, згенерований із наданого матеріалу.",
            category="Інше", topics=topics)

    async def explain_answer(self, stem: str, options: list[dict], chosen_ids: list[str],
                             correct_ids: list[str], language: str) -> str:
        by_id = {str(o["id"]): o["text"] for o in options}
        chosen = set(str(i) for i in chosen_ids)
        correct = set(str(i) for i in correct_ids)
        wrong_chosen = [by_id.get(i, "—") for i in chosen if i not in correct]
        missed = [by_id.get(i, "—") for i in correct if i not in chosen]
        parts: list[str] = []
        for w in wrong_chosen:
            parts.append(f"Варіант «{w}» не підходить як відповідь на «{stem.strip()[:120]}» — "
                         f"він не задовольняє умову питання.")
        for mcorr in missed:
            parts.append(f"Правильний варіант «{mcorr}» ви не обрали, хоча саме він відповідає умові "
                         f"питання.")
        if not parts:
            parts.append("Ваша відповідь не збігається з правильною для цього питання.")
        return " ".join(parts)

    async def grade_open(self, stem: str, expected: str | None, answer: str,
                         language: str) -> tuple[bool, str]:
        text = (answer or "").strip()
        if len(text) < 15:
            return False, "Відповідь закоротка — розкрийте думку повніше (щонайменше кілька речень)."
        ref = {w.lower() for w in re.findall(r"[A-Za-zА-Яа-яІіЇїЄєҐґ']{4,}", f"{stem} {expected or ''}")}
        ans = {w.lower() for w in re.findall(r"[A-Za-zА-Яа-яІіЇїЄєҐґ']{4,}", text)}
        if not ref or len(ref & ans) >= 2:
            return True, "Відповідь зараховано (офлайн-перевірка за ключовими поняттями)."
        return False, "Відповідь слабко повʼязана з питанням — згадайте ключові поняття теми."


def _shuffle(opts: list[OptionDraft], seed_text: str) -> list[OptionDraft]:
    h = int(hashlib.md5(seed_text.encode("utf-8")).hexdigest(), 16)
    k = h % max(1, len(opts))
    return opts[k:] + opts[:k]
