from __future__ import annotations

import math
from collections import defaultdict
from typing import Sequence

import numpy as np
from scipy.optimize import minimize

from .base import Interaction


def _seq_loglik(params: np.ndarray, sequences: list[list[int]]) -> float:
    L0, T, S, G = params
    neg_ll = 0.0
    for seq in sequences:
        p = L0
        for y in seq:
            p_correct = p * (1 - S) + (1 - p) * G
            p_correct = min(max(p_correct, 1e-6), 1 - 1e-6)
            neg_ll -= math.log(p_correct if y == 1 else (1 - p_correct))
            if y == 1:
                p_post = p * (1 - S) / p_correct
            else:
                p_post = p * S / (1 - p_correct)
            p = p_post + (1 - p_post) * T
    return neg_ll


class BKTStrategy:

    name = "bkt"

    def __init__(self, max_iter: int = 200):
        self.max_iter = max_iter
        self.params: dict[str, tuple[float, float, float, float]] = {}
        self._default = (0.3, 0.1, 0.1, 0.2)

    def fit(self, interactions: Sequence[Interaction]) -> None:
        by_skill: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
        for it in interactions:
            by_skill[it.skill_id][it.student_id].append(it.correct)

        bounds = [(0.01, 0.99), (0.01, 0.99), (0.01, 0.5), (0.01, 0.5)]
        for skill, per_student in by_skill.items():
            sequences = [s for s in per_student.values() if s]
            if not sequences:
                continue
            best = None
            for x0 in ([0.3, 0.1, 0.1, 0.2], [0.5, 0.2, 0.2, 0.3]):
                res = minimize(_seq_loglik, np.array(x0), args=(sequences,),
                               method="L-BFGS-B", bounds=bounds,
                               options={"maxiter": self.max_iter})
                if best is None or res.fun < best.fun:
                    best = res
            self.params[skill] = tuple(best.x)

    def new_state(self) -> dict:
        return {"pL": {}}

    def _p(self, skill_id: str):
        return self.params.get(skill_id, self._default)

    def predict(self, state: dict, skill_id: str, item_id: str) -> float:
        L0, _T, S, G = self._p(skill_id)
        p = state["pL"].get(skill_id, L0)
        return p * (1 - S) + (1 - p) * G

    def update(self, state: dict, skill_id: str, item_id: str, correct: int) -> None:
        L0, T, S, G = self._p(skill_id)
        p = state["pL"].get(skill_id, L0)
        p_correct = p * (1 - S) + (1 - p) * G
        p_correct = min(max(p_correct, 1e-6), 1 - 1e-6)
        if correct == 1:
            p_post = p * (1 - S) / p_correct
        else:
            p_post = p * S / (1 - p_correct)
        state["pL"][skill_id] = p_post + (1 - p_post) * T

    def export_params(self) -> list[dict]:
        return [
            {"skill_id": k, "p_init": v[0], "p_transit": v[1], "p_slip": v[2], "p_guess": v[3]}
            for k, v in self.params.items()
        ]
