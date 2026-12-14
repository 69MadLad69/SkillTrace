from __future__ import annotations

import numpy as np
import pandas as pd

from ..kt.base import Interaction

_USER_COLS = ["user_id", "student_id", "studentId"]
_SKILL_COLS = ["skill_id", "skill", "skillName", "skill_name", "KC(Default)"]
_ITEM_COLS = ["problem_id", "item_id", "problemId", "assignment_id"]
_CORRECT_COLS = ["correct", "is_correct", "correctness"]
_ORDER_COLS = ["problem_log_id", "order_id", "timestamp", "start_time", "endTime", "order"]


def _pick(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def load_assistments(path: str, max_rows: int | None = None) -> list[Interaction]:
    header = pd.read_csv(path, nrows=0, encoding="latin-1")
    cols = list(header.columns)

    def pick(cands: list[str]) -> str | None:
        for c in cands:
            if c in cols:
                return c
        return None

    user = pick(_USER_COLS)
    skill = pick(_SKILL_COLS)
    item = pick(_ITEM_COLS)
    correct = pick(_CORRECT_COLS)
    order = pick(_ORDER_COLS)
    if not (user and skill and correct):
        raise ValueError(
            f"Could not identify required columns. Found: {cols[:20]}…"
        )

    usecols = [c for c in (user, skill, item, correct, order) if c]
    df = pd.read_csv(path, encoding="latin-1", low_memory=False,
                     usecols=usecols, nrows=max_rows)

    df = df[df[skill].notna()].copy()
    df[correct] = pd.to_numeric(df[correct], errors="coerce")
    df = df[df[correct].isin([0, 1])]
    if item is None:
        item = skill
    if order and order in df.columns:
        df = df.sort_values([user, order])
    else:
        df = df.sort_index()

    return [
        Interaction(student_id=str(r[user]), skill_id=str(r[skill]),
                    item_id=str(r[item]), correct=int(r[correct]))
        for r in df.to_dict("records")
    ]


def make_synthetic(n_students: int = 400, n_skills: int = 20,
                   max_opps: int = 15, seed: int = 7) -> list[Interaction]:
    rng = np.random.default_rng(seed)
    skills = [f"s{j}" for j in range(n_skills)]
    params = {
        s: (float(rng.uniform(0.1, 0.4)),
            float(rng.uniform(0.05, 0.3)),
            float(rng.uniform(0.05, 0.3)),
            float(rng.uniform(0.1, 0.35)))
        for s in skills
    }
    out: list[Interaction] = []
    for i in range(n_students):
        sid = f"u{i}"
        my_skills = rng.choice(skills, size=rng.integers(3, 8), replace=False)
        for sk in my_skills:
            L0, T, S, G = params[sk]
            known = rng.random() < L0
            for _ in range(int(rng.integers(3, max_opps))):
                p_correct = (1 - S) if known else G
                y = int(rng.random() < p_correct)
                out.append(Interaction(sid, sk, sk, y))
                if not known and rng.random() < T:
                    known = True
    return out


def student_level_split(interactions: list[Interaction], test_frac: float = 0.3,
                        seed: int = 7) -> tuple[list[Interaction], list[Interaction]]:
    students = sorted({it.student_id for it in interactions})
    rng = np.random.default_rng(seed)
    rng.shuffle(students)
    n_test = max(1, int(len(students) * test_frac))
    test_ids = set(students[:n_test])
    train = [it for it in interactions if it.student_id not in test_ids]
    test = [it for it in interactions if it.student_id in test_ids]
    return train, test
