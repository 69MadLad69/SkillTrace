from __future__ import annotations

from uuid import UUID

from app.application.dto import (CourseMasteryOut, ItemNav, ItemOut, NextItemOut,
                                 QuestionResult, StudentItemOut, StudentOption,
                                 StudentQuestion, SubmitResultOut, TopicMasteryOut,
                                 TopicOut)
from app.infrastructure.knowledge import knowledge
from app.infrastructure.repositories.learning_repo import LearningRepository


class NotFound(Exception): ...
class NotAQuiz(Exception): ...


class LearningService:
    def __init__(self, repo: LearningRepository):
        self.repo = repo

    async def _progress_parts(self, student_id, course_id):
        flat = await self.repo.flat_items(course_id)
        done = await self.repo.completed_ids(student_id, course_id)
        total = len(flat) or 1
        progress = round(len([i for i, *_ in flat if i in done]) / total * 100)
        next_item = next((i for i, *_ in flat if i not in done), None)
        return flat, done, progress, next_item

    async def course_topics(self, student_id: UUID | None, course_id: UUID,
                            enrolled: bool) -> tuple[list[TopicOut], int | None, str | None]:
        done: set = set()
        next_item = None
        progress = None
        if enrolled and student_id:
            _flat, done, progress, next_item = await self._progress_parts(student_id, course_id)
        topics_out: list[TopicOut] = []
        for t in await self.repo.topics(course_id):
            items: list[ItemOut] = []
            ndone = 0
            for it in t.items:
                kind = "quiz" if it.type == "quiz" else "lesson"
                if not enrolled:
                    st = "not_started"
                elif it.id in done:
                    st, ndone = "completed", ndone + 1
                elif it.id == next_item:
                    st = "in_progress"
                else:
                    st = "not_started"
                items.append(ItemOut(id=str(it.id), kind=kind, title=it.title, status=st))
            tprog = round(ndone / len(t.items) * 100) if enrolled and t.items else (0 if enrolled else None)
            topics_out.append(TopicOut(id=str(t.id), title=t.title, progress=tprog, items=items))
        return topics_out, progress, (str(next_item) if next_item else None)

    async def next_topic_label(self, student_id: UUID, course_id: UUID) -> str:
        flat, done, _p, next_item = await self._progress_parts(student_id, course_id)
        for iid, _k, _t, _tid, ttitle in flat:
            if iid == next_item:
                return ttitle
        return "Завершено"

    async def get_item(self, student_id: UUID, course_id: UUID, item_id: UUID) -> StudentItemOut:
        item = await self.repo.get_item(item_id)
        if item is None:
            raise NotFound()
        flat = await self.repo.flat_items(course_id)
        ids = [i for i, *_ in flat]
        pos = ids.index(item_id)
        nav = ItemNav(topicTitle=await self.repo.topic_title(item.topic_id), index=pos + 1,
                      total=len(ids), prevItemId=str(ids[pos - 1]) if pos > 0 else None,
                      nextItemId=str(ids[pos + 1]) if pos < len(ids) - 1 else None)
        questions = [StudentQuestion(id=str(q.id), type=q.type, stem=q.stem,
                                     options=[StudentOption(id=str(o.id), text=o.text) for o in q.options])
                     for q in item.questions]
        return StudentItemOut(id=str(item.id), type=item.type, title=item.title,
                              content=item.content, url=item.media_url, filename=item.filename,
                              questions=questions, completed=await self.repo.is_completed(student_id, item_id),
                              nav=nav)

    async def complete(self, student_id: UUID, course_id: UUID, item_id: UUID) -> SubmitResultOut:
        if await self.repo.get_item(item_id) is None:
            raise NotFound()
        await self.repo.mark_complete(student_id, item_id)
        _f, _d, progress, nxt = await self._progress_parts(student_id, course_id)
        return SubmitResultOut(score=100, results=[], progress=progress,
                               nextItemId=str(nxt) if nxt else None)

    async def submit(self, session, student_id: UUID, course_id: UUID, item_id: UUID,
                     answers: dict[str, list[str]]) -> SubmitResultOut:
        item = await self.repo.get_item(item_id)
        if item is None:
            raise NotFound()
        if item.type != "quiz":
            raise NotAQuiz()
        skill_id = item.topic_id
        results: list[QuestionResult] = []
        correct_count = 0
        for q in item.questions:
            given = set(answers.get(str(q.id), []))
            correct_ids = [str(o.id) for o in q.options if o.is_correct]
            feedback = None
            if q.type == "open":
                from app.core.config import settings
                from app.infrastructure.ai import get_provider
                raw = next(iter(given), "") if given else ""
                text = (raw or "").strip()[: settings.ai_open_answer_max_chars]
                correct_ids = []
                if not text:
                    ok, feedback = False, "Ви не надали відповіді."
                else:
                    ok, feedback = await get_provider().grade_open(q.stem, q.answer, text, "uk")
            else:
                ok = given == set(correct_ids)
            if ok:
                correct_count += 1
            await self.repo.add_attempt(student_id, q.id, skill_id, ok)
            await knowledge.record(session, student_id, skill_id, 1 if ok else 0)
            results.append(QuestionResult(questionId=str(q.id), correct=ok,
                                          correctOptionIds=correct_ids, feedback=feedback))
        score = round(correct_count / len(item.questions) * 100) if item.questions else 100
        await self.repo.mark_complete(student_id, item_id)
        _f, _d, progress, nxt = await self._progress_parts(student_id, course_id)
        ai_on = await self.repo.course_ai_explanations(course_id)
        return SubmitResultOut(score=score, results=results, progress=progress,
                               nextItemId=str(nxt) if nxt else None,
                               aiExplanationsEnabled=ai_on)

    async def course_mastery(self, session, student_id: UUID, course_id: UUID) -> CourseMasteryOut:
        algo = await self.repo.course_algorithm(course_id)
        rows: list[TopicMasteryOut] = []
        for t in await self.repo.topics(course_id):
            mv = await self.repo.materialized_mastery(student_id, t.id, algo)
            rows.append(TopicMasteryOut(topicId=str(t.id), title=t.title, mastery=round(mv * 100)))
        overall = round(sum(r.mastery for r in rows) / len(rows)) if rows else 0
        weakest = min(rows, key=lambda r: r.mastery).topicId if rows else None
        return CourseMasteryOut(courseId=str(course_id), algorithm=algo, overall=overall,
                                weakestTopicId=weakest, topics=rows)

    async def adaptive_next(self, session, student_id: UUID, course_id: UUID) -> NextItemOut:
        flat, done, _p, _n = await self._progress_parts(student_id, course_id)
        algo = await self.repo.course_algorithm(course_id)
        mastery: dict[UUID, float] = {}
        for t in await self.repo.topics(course_id):
            mastery[t.id] = await self.repo.materialized_mastery(student_id, t.id, algo)
        cands = []
        for iid, _k, _t, tid, _tt in flat:
            if iid not in done:
                cands.append((mastery.get(tid, 0.0), iid, tid))
        if not cands:
            return NextItemOut(itemId=None, topicId=None, reason="Курс завершено")
        cands.sort(key=lambda c: c[0])
        _m, iid, tid = cands[0]
        return NextItemOut(itemId=str(iid), topicId=str(tid),
                           reason="Обрано тему з найнижчим засвоєнням")
