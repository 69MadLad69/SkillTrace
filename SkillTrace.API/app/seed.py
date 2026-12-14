from __future__ import annotations

import numpy as np
from sqlalchemy import select

from app.core.database import Base, SessionFactory, engine
from app.core.security import hash_password
from app.infrastructure.db import models as m
from app.seed_content import COURSES


async def create_all() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


_FIRST = ["Олег", "Марія", "Іван", "Софія", "Назар", "Юлія", "Тарас", "Ірина",
          "Дмитро", "Катерина", "Андрій", "Оксана", "Віктор", "Наталія", "Богдан",
          "Аліна", "Сергій", "Вікторія", "Роман", "Ольга", "Максим", "Анна",
          "Павло", "Христина", "Денис", "Тетяна", "Артем", "Лілія", "Юрій", "Галина"]
_LAST = ["Коваль", "Шевченко", "Бондар", "Ткаченко", "Мороз", "Кравець", "Поліщук",
         "Гриценко", "Савченко", "Руденко", "Лисенко", "Марченко", "Клименко",
         "Петренко", "Захарченко", "Білик", "Данилюк", "Павленко", "Козак", "Федина"]


async def _build_course(s, spec: dict, owner_id, tags_cache: dict, created_at=None) -> m.Course:
    course = m.Course(owner_id=owner_id, title=spec["title"], description=spec["description"],
                      category=spec["category"], visibility=spec["visibility"],
                      is_published=(spec["visibility"] == "public"),
                      ai_explanations=spec.get("ai", False))
    if created_at is not None:
        course.created_at = created_at
    course.tags = []
    for name in spec.get("tags", []):
        tag = tags_cache.get(name)
        if tag is None:
            tag = (await s.execute(select(m.Tag).where(m.Tag.name == name))).scalar_one_or_none() \
                or m.Tag(name=name)
            if tag.id is None:
                s.add(tag); await s.flush()
            tags_cache[name] = tag
        course.tags.append(tag)
    s.add(course); await s.flush()

    for ti, topic in enumerate(spec["topics"]):
        t = m.Topic(course_id=course.id, title=topic["title"], order_index=ti)
        s.add(t); await s.flush()
        lesson = m.ContentItem(topic_id=t.id, type="lesson", title=f"{topic['title']}: теорія",
                               content=topic["lesson"], order_index=0)
        quiz = m.ContentItem(topic_id=t.id, type="quiz", title=f"{topic['title']}: тест", order_index=1)
        s.add_all([lesson, quiz]); await s.flush()
        for qi, (stem, options) in enumerate(topic["questions"]):
            q = m.Question(item_id=quiz.id, type="single", stem=stem, order_index=qi)
            s.add(q); await s.flush()
            for oi, (text, is_correct) in enumerate(options):
                s.add(m.QuestionOption(question_id=q.id, text=text, is_correct=is_correct, order_index=oi))
    return course


async def seed_demo() -> None:
    async with SessionFactory() as s:
        if (await s.execute(select(m.User).limit(1))).scalar_one_or_none():
            return
        roles = {name: m.Role(name=name) for name in ("user", "admin")}
        s.add_all(roles.values()); await s.flush()

        def mk(email, full, role_names=("user",), pw="password123"):
            u = m.User(email=email, full_name=full, password_hash=hash_password(pw))
            u.roles = [roles[r] for r in role_names]
            return u

        student = mk("student@demo.io", "Олена Петренко")
        teacher = mk("teacher@demo.io", "Андрій Мельник")
        admin = mk("admin@demo.io", "Demo Admin", ["user", "admin"])
        s.add_all([student, teacher, admin]); await s.flush()

        pyrand = __import__("random").Random(2024)
        teachers = [mk(f"teacher{i}@demo.io", f"{pyrand.choice(_FIRST)} {pyrand.choice(_LAST)}")
                    for i in range(1, 7)]
        students = [mk(f"student{i}@demo.io", f"{pyrand.choice(_FIRST)} {pyrand.choice(_LAST)}")
                    for i in range(1, 41)]
        s.add_all(teachers + students); await s.flush()

        tags_cache: dict = {}
        from datetime import datetime, timedelta, timezone
        _base_now = datetime.now(timezone.utc)
        _total = len(COURSES)
        demo_courses, other_courses = [], []
        for idx, spec in enumerate(COURSES):
            made = _base_now - timedelta(days=(_total - idx) * 3, hours=idx)
            if idx < 2:
                c = await _build_course(s, spec, teacher.id, tags_cache, created_at=made)
                demo_courses.append(c)
            else:
                owner = teachers[idx % len(teachers)]
                c = await _build_course(s, spec, owner.id, tags_cache, created_at=made)
                other_courses.append(c)

        c1 = demo_courses[0]
        s.add(m.Enrollment(student_id=student.id, course_id=c1.id)); await s.flush()

        for st in students:
            k = int(np.random.default_rng(sum(ord(ch) for ch in st.email)).integers(2, len(other_courses) + 1))
            for c in pyrand.sample(other_courses, min(k, len(other_courses))):
                s.add(m.Enrollment(student_id=st.id, course_id=c.id))
        await s.flush()

        group = m.Group(owner_id=teacher.id, name="Група А-11",
                        description="Демонстраційна навчальна група.")
        s.add(group); await s.flush()
        s.add(m.GroupMember(group_id=group.id, user_id=student.id))
        s.add(m.GroupCourseAssignment(group_id=group.id, course_id=c1.id, user_id=None, hidden=False))

        for gi in range(12):
            owner = teachers[gi % len(teachers)]
            g = m.Group(owner_id=owner.id, name=f"Група {chr(ord('Б') + gi % 20)}-{10 + gi}",
                        description="Навчальна група.")
            s.add(g); await s.flush()
            members = pyrand.sample(students, int(np.random.default_rng(100 + gi).integers(3, 9)))
            for mem in members:
                s.add(m.GroupMember(group_id=g.id, user_id=mem.id))
            for c in pyrand.sample(other_courses, min(2, len(other_courses))):
                s.add(m.GroupCourseAssignment(group_id=g.id, course_id=c.id, user_id=None,
                                              hidden=(gi % 5 == 0)))
            if members:
                s.add(m.GroupCourseAssignment(group_id=g.id, course_id=pyrand.choice(other_courses).id,
                                              user_id=members[0].id, hidden=False))
        await s.flush()

        _COMMENTS = [
            "Дуже корисний курс, матеріал подано зрозуміло.",
            "Непогано, але хотілося б більше прикладів.",
            "Чудова структура, тести закріплюють знання.",
            "Трохи складно на початку, та загалом сподобалось.",
            "Рекомендую всім початківцям.",
            "Практичні завдання — найкраще в курсі.",
            "", "", "",
        ]
        rateable = demo_courses + other_courses
        for st in students[:30]:
            for c in pyrand.sample(rateable, min(3, len(rateable))):
                stars = int(np.random.default_rng(sum(ord(x) for x in st.email + str(c.id))).integers(3, 6))
                s.add(m.CourseRating(course_id=c.id, user_id=st.id, stars=stars,
                                     comment=pyrand.choice(_COMMENTS),
                                     progress_at_review=int(pyrand.choice([20, 33, 50, 66, 80, 100]))))
        s.add(m.CourseRating(course_id=c1.id, user_id=student.id, stars=5,
                             comment="Найкращий курс для повторення часів! Тести дуже допомогли.",
                             progress_at_review=66))
        await s.flush()

        from app.infrastructure.ai.offline import OfflineProvider
        offline = OfflineProvider()
        sample = ("Фотосинтез — це процес перетворення світлової енергії на хімічну. "
                  "Хлорофіл — пігмент, що поглинає світло. Стомати — пори для газообміну. "
                  "Глюкоза — продукт фотосинтезу, що запасає енергію.")
        for owner, title, src in [(student, "Біологія: фотосинтез", "конспект.txt"),
                                  (students[0], "Python: основи", "python.txt"),
                                  (students[1], "SQL: запити", "sql.txt")]:
            cards = await offline.generate_flashcards(sample, 6, "uk")
            deck = m.FlashcardDeck(owner_id=owner.id, title=title, source_name=src, provider="offline")
            s.add(deck); await s.flush()
            for i, cd in enumerate(cards):
                s.add(m.Flashcard(deck_id=deck.id, front=cd.front, back=cd.back, order_index=i))

        await s.commit()


async def seed_demo_mastery(knowledge) -> None:
    async with SessionFactory() as s:
        if (await s.execute(select(m.EngineState).limit(1))).scalar_one_or_none():
            return
        student = (await s.execute(
            select(m.User).where(m.User.email == "student@demo.io"))).scalar_one_or_none()
        if student is None:
            return
        course_ids = (await s.execute(select(m.Enrollment.course_id).where(
            m.Enrollment.student_id == student.id))).scalars().all()
        rng = np.random.default_rng(42)
        for cid in course_ids:
            topics = (await s.execute(select(m.Topic).where(m.Topic.course_id == cid)
                                      .order_by(m.Topic.order_index))).scalars().all()
            for idx, t in enumerate(topics):
                acc = max(0.3, 0.9 - 0.2 * idx)
                for _ in range(6):
                    await knowledge.record(s, student.id, t.id, int(rng.random() < acc))


async def seed_bulk_activity(knowledge) -> None:
    from datetime import datetime, timedelta, timezone

    async with SessionFactory() as s:
        probe = (await s.execute(
            select(m.User).where(m.User.email == "student1@demo.io"))).scalar_one_or_none()
        if probe is None:
            return
        if (await s.execute(select(m.EngineState).where(
                m.EngineState.student_id == probe.id).limit(1))).scalar_one_or_none():
            return

        students = (await s.execute(
            select(m.User).where(m.User.email.like("student%@demo.io"),
                                 m.User.email != "student@demo.io"))).scalars().all()
        now = datetime.now(timezone.utc)
        rng = np.random.default_rng(777)

        for st in students:
            cids = (await s.execute(select(m.Enrollment.course_id).where(
                m.Enrollment.student_id == st.id))).scalars().all()
            if not cids:
                continue
            states = {a: knowledge.strategies[a].new_state() for a in ("bkt", "irt")}
            ability = float(rng.uniform(0.4, 0.9))
            touched: set = set()
            for cid in cids:
                topics = (await s.execute(select(m.Topic).where(m.Topic.course_id == cid)
                                          .order_by(m.Topic.order_index))).scalars().all()
                done_topics = int(rng.integers(1, len(topics) + 1)) if topics else 0
                for idx, t in enumerate(topics[:done_topics]):
                    p = min(0.97, max(0.08, ability - 0.05 * idx + float(rng.uniform(-0.1, 0.1))))
                    attempted = False
                    for it in t.items:
                        if it.type != "quiz":
                            continue
                        for q in it.questions:
                            correct = int(rng.random() < p)
                            for a in ("bkt", "irt"):
                                knowledge.strategies[a].update(states[a], str(t.id), str(t.id), correct)
                            when = now - timedelta(days=int(rng.integers(0, 30)),
                                                   hours=int(rng.integers(0, 24)))
                            s.add(m.QuestionAttempt(student_id=st.id, question_id=q.id,
                                                    skill_id=t.id, is_correct=bool(correct),
                                                    created_at=when))
                            attempted = True
                        touched.add(t.id)
                    if attempted:
                        when = now - timedelta(days=int(rng.integers(0, 30)))
                        for it in t.items:
                            s.add(m.ItemCompletion(student_id=st.id, item_id=it.id, completed_at=when))
            for a in ("bkt", "irt"):
                s.add(m.EngineState(student_id=st.id, algorithm=a, state=states[a]))
                for skill in touched:
                    mv = float(knowledge.strategies[a].predict(states[a], str(skill), str(skill)))
                    s.add(m.StudentKnowledgeState(student_id=st.id, skill_id=skill,
                                                  algorithm=a, mastery_probability=mv))
            await s.commit()
