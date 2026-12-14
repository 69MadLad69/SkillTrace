from __future__ import annotations

from collections import defaultdict
from typing import Sequence

import numpy as np

from .base import Interaction


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + np.exp(-x))


class IRTStrategy:
    name = "irt"

    def __init__(self, item_level: bool = False, outer_iter: int = 15,
                 prior_tau: float = 1.0, reg: float = 1.0):
        self.item_level = item_level
        self.outer_iter = outer_iter
        self.prior_tau = prior_tau
        self.reg = reg
        self.a: dict[str, float] = {}
        self.b: dict[str, float] = {}

    def _key(self, it: Interaction) -> str:
        return it.item_id if self.item_level else it.skill_id

    def fit(self, interactions: Sequence[Interaction]) -> None:
        items: dict[str, list[tuple[str, int]]] = defaultdict(list)
        students: dict[str, list[tuple[str, int]]] = defaultdict(list)
        for it in interactions:
            k = self._key(it)
            items[k].append((it.student_id, it.correct))
            students[it.student_id].append((k, it.correct))

        a = {k: 1.0 for k in items}
        b = {k: 0.0 for k in items}
        theta = {s: 0.0 for s in students}

        for _ in range(self.outer_iter):
            for s, resp in students.items():
                th = theta[s]
                g = -self.prior_tau * th
                h = -self.prior_tau
                for k, y in resp:
                    p = _sigmoid(a[k] * (th - b[k]))
                    g += a[k] * (y - p)
                    h -= (a[k] ** 2) * p * (1 - p)
                theta[s] = th - g / h if h != 0 else th

            for k, resp in items.items():
                ak, bk = a[k], b[k]
                g = -self.reg * bk
                h = -self.reg
                for s, y in resp:
                    p = _sigmoid(ak * (theta[s] - bk))
                    g += -ak * (y - p)
                    h -= (ak ** 2) * p * (1 - p)
                bk = bk - g / h if h != 0 else bk
                bk = float(np.clip(bk, -4.0, 4.0))
                g = -self.reg * (ak - 1.0)
                h = -self.reg
                for s, y in resp:
                    p = _sigmoid(ak * (theta[s] - bk))
                    g += (y - p) * (theta[s] - bk)
                    h -= ((theta[s] - bk) ** 2) * p * (1 - p)
                ak = ak - g / h if h != 0 else ak
                ak = float(np.clip(ak, 0.2, 3.0))
                a[k], b[k] = ak, bk

        self.a, self.b = a, b

    def new_state(self) -> dict:
        return {"theta": 0.0, "resp": []}

    def _ab(self, key: str) -> tuple[float, float]:
        return self.a.get(key, 1.0), self.b.get(key, 0.0)

    def predict(self, state: dict, skill_id: str, item_id: str) -> float:
        key = item_id if self.item_level else skill_id
        a, b = self._ab(key)
        return float(_sigmoid(a * (state["theta"] - b)))

    def update(self, state: dict, skill_id: str, item_id: str, correct: int) -> None:
        key = item_id if self.item_level else skill_id
        state["resp"].append((key, correct))
        th = state["theta"]
        for _ in range(5):
            g = -self.prior_tau * th
            h = -self.prior_tau
            for k, y in state["resp"]:
                a, b = self._ab(k)
                p = _sigmoid(a * (th - b))
                g += a * (y - p)
                h -= (a ** 2) * p * (1 - p)
            if h == 0:
                break
            step = g / h
            th -= step
            if abs(step) < 1e-4:
                break
        state["theta"] = float(np.clip(th, -6.0, 6.0))

    def export_params(self) -> list[dict]:
        return [{"item": k, "discrimination": self.a[k], "difficulty": self.b[k]} for k in self.a]
