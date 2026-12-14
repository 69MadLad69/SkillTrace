from __future__ import annotations

from uuid import UUID

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db import models as m
from ktlab.kt import Interaction, make_strategy

ALGOS = ("bkt", "irt")


class KnowledgeService:
    def __init__(self):
        self.strategies = {a: make_strategy(a) for a in ALGOS}
        self._fitted = False

    def fit(self, skill_ids: list[str]) -> None:
        rng = np.random.default_rng(13)
        data: list[Interaction] = []
        for sk in (skill_ids or ["s0"]):
            L0, T, S, G = 0.25, 0.15, 0.1, 0.2
            for st in range(40):
                known = rng.random() < L0
                for _ in range(int(rng.integers(4, 11))):
                    p = (1 - S) if known else G
                    data.append(Interaction(f"seed{st}", sk, sk, int(rng.random() < p)))
                    if not known and rng.random() < T:
                        known = True
        for strat in self.strategies.values():
            strat.fit(data)
        self._fitted = True

    async def _load_state(self, session: AsyncSession, student_id: UUID, algo: str) -> tuple[m.EngineState | None, dict]:
        res = await session.execute(
            select(m.EngineState).where(m.EngineState.student_id == student_id,
                                        m.EngineState.algorithm == algo))
        row = res.scalar_one_or_none()
        state = dict(row.state) if row and row.state else self.strategies[algo].new_state()
        return row, state

    async def record(self, session: AsyncSession, student_id: UUID, skill_id: UUID,
                     correct: int) -> None:
        sk = str(skill_id)
        for algo in ALGOS:
            strat = self.strategies[algo]
            row, state = await self._load_state(session, student_id, algo)
            strat.update(state, sk, sk, correct)
            mastery = float(strat.predict(state, sk, sk))
            if row is None:
                session.add(m.EngineState(student_id=student_id, algorithm=algo, state=state))
            else:
                row.state = state
            await self._upsert_mastery(session, student_id, skill_id, algo, mastery)
        await session.commit()

    async def _upsert_mastery(self, session, student_id, skill_id, algo, mastery) -> None:
        res = await session.execute(
            select(m.StudentKnowledgeState).where(
                m.StudentKnowledgeState.student_id == student_id,
                m.StudentKnowledgeState.skill_id == skill_id,
                m.StudentKnowledgeState.algorithm == algo))
        row = res.scalar_one_or_none()
        if row is None:
            session.add(m.StudentKnowledgeState(student_id=student_id, skill_id=skill_id,
                                                algorithm=algo, mastery_probability=mastery))
        else:
            row.mastery_probability = mastery

    async def mastery(self, session: AsyncSession, student_id: UUID, skill_id: UUID, algo: str) -> float:
        sk = str(skill_id)
        _row, state = await self._load_state(session, student_id, algo)
        return float(self.strategies[algo].predict(state, sk, sk))


knowledge = KnowledgeService()
