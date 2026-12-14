from __future__ import annotations

from collections import defaultdict
from typing import Sequence

import numpy as np
from scipy.optimize import minimize

from ..kt.base import Interaction
from ..kt.bkt import BKTStrategy
from ..kt.irt import IRTStrategy

try:
    from numba import njit
except ImportError:
    def njit(*_args, **_kwargs):
        def wrap(fn):
            return fn
        return wrap


@njit(cache=True)
def _loglik(L0, T, S, G, ys, starts):
    neg_ll = 0.0
    for k in range(len(starts) - 1):
        p = L0
        for j in range(starts[k], starts[k + 1]):
            y = ys[j]
            pc = p * (1 - S) + (1 - p) * G
            pc = min(max(pc, 1e-6), 1 - 1e-6)
            if y == 1:
                neg_ll -= np.log(pc)
                pp = p * (1 - S) / pc
            else:
                neg_ll -= np.log(1 - pc)
                pp = p * S / (1 - pc)
            p = pp + (1 - pp) * T
    return neg_ll


def _pack(sequences: list[list[int]]) -> tuple[np.ndarray, np.ndarray]:
    ys = np.fromiter((y for s in sequences for y in s), dtype=np.int64)
    starts = np.zeros(len(sequences) + 1, dtype=np.int64)
    starts[1:] = np.cumsum([len(s) for s in sequences])
    return ys, starts


class FastBKT(BKTStrategy):
    def fit(self, interactions: Sequence[Interaction]) -> None:
        by_skill: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
        for it in interactions:
            by_skill[it.skill_id][it.student_id].append(it.correct)
        bounds = [(0.01, 0.99), (0.01, 0.99), (0.01, 0.5), (0.01, 0.5)]
        for skill, per_student in by_skill.items():
            sequences = [s for s in per_student.values() if s]
            if not sequences:
                continue
            ys, starts = _pack(sequences)

            def f(x, ys=ys, starts=starts):
                return _loglik(x[0], x[1], x[2], x[3], ys, starts)

            best = None
            for x0 in ([0.3, 0.1, 0.1, 0.2], [0.5, 0.2, 0.2, 0.3]):
                res = minimize(f, np.array(x0), method="L-BFGS-B", bounds=bounds,
                               options={"maxiter": self.max_iter})
                if best is None or res.fun < best.fun:
                    best = res
            self.params[skill] = tuple(best.x)


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


class FastIRT(IRTStrategy):
    def fit(self, interactions: Sequence[Interaction]) -> None:
        keys = [self._key(it) for it in interactions]
        kid = {k: i for i, k in enumerate(dict.fromkeys(keys))}
        sid = {s: i for i, s in enumerate(dict.fromkeys(it.student_id for it in interactions))}
        ki = np.fromiter((kid[k] for k in keys), dtype=np.int64)
        si = np.fromiter((sid[it.student_id] for it in interactions), dtype=np.int64)
        y = np.fromiter((it.correct for it in interactions), dtype=float)
        nk, ns = len(kid), len(sid)
        a, b, th = np.ones(nk), np.zeros(nk), np.zeros(ns)
        tau, reg = self.prior_tau, self.reg
        for _ in range(self.outer_iter):
            p = _sig(a[ki] * (th[si] - b[ki]))
            g = -tau * th + np.bincount(si, a[ki] * (y - p), ns)
            h = -tau - np.bincount(si, a[ki] ** 2 * p * (1 - p), ns)
            th = np.where(h != 0, th - g / h, th)
            p = _sig(a[ki] * (th[si] - b[ki]))
            g = -reg * b + np.bincount(ki, -a[ki] * (y - p), nk)
            h = -reg - np.bincount(ki, a[ki] ** 2 * p * (1 - p), nk)
            b = np.clip(np.where(h != 0, b - g / h, b), -4.0, 4.0)
            d = th[si] - b[ki]
            p = _sig(a[ki] * d)
            g = -reg * (a - 1.0) + np.bincount(ki, (y - p) * d, nk)
            h = -reg - np.bincount(ki, d ** 2 * p * (1 - p), nk)
            a = np.clip(np.where(h != 0, a - g / h, a), 0.2, 3.0)
        inv = list(kid)
        self.a = {inv[i]: float(a[i]) for i in range(nk)}
        self.b = {inv[i]: float(b[i]) for i in range(nk)}

    def new_state(self) -> dict:
        return {"theta": 0.0, "resp": [], "_a": [], "_b": [], "_y": []}

    def update(self, state: dict, skill_id: str, item_id: str, correct: int) -> None:
        key = item_id if self.item_level else skill_id
        a_k, b_k = self._ab(key)
        state["resp"].append((key, correct))
        state["_a"].append(a_k)
        state["_b"].append(b_k)
        state["_y"].append(correct)
        A = np.asarray(state["_a"])
        B = np.asarray(state["_b"])
        Y = np.asarray(state["_y"], float)
        th = state["theta"]
        for _ in range(5):
            p = _sig(A * (th - B))
            g = -self.prior_tau * th + float(np.sum(A * (Y - p)))
            h = -self.prior_tau - float(np.sum(A ** 2 * p * (1 - p)))
            if h == 0:
                break
            step = g / h
            th -= step
            if abs(step) < 1e-4:
                break
        state["theta"] = float(np.clip(th, -6.0, 6.0))


def check_equivalence(train: Sequence[Interaction], test: Sequence[Interaction]) -> dict:
    from .crossval import collect_detailed

    out = {}
    for name, ref, fast in [("bkt", BKTStrategy(), FastBKT()),
                            ("irt", IRTStrategy(), FastIRT()),
                            ("irt_item", IRTStrategy(item_level=True), FastIRT(item_level=True))]:
        ref.fit(train)
        fast.fit(train)
        _, p_ref, *_ = collect_detailed(ref, test)
        _, p_fast, *_ = collect_detailed(fast, test)
        if name == "bkt":
            d_par = max(max(abs(x - y) for x, y in zip(ref.params[k], fast.params[k]))
                        for k in ref.params)
        else:
            d_par = max(max(abs(ref.a[k] - fast.a[k]), abs(ref.b[k] - fast.b[k])) for k in ref.a)
        out[name] = {"max_param_diff": float(d_par),
                     "max_pred_diff": float(np.max(np.abs(p_ref - p_fast)))}
    return out
