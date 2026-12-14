from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Callable, Sequence

import numpy as np

from ..kt.base import Interaction
from .accel import FastBKT, FastIRT


class SkillRate:

    name = "skill_rate"

    def fit(self, train: Sequence[Interaction]) -> None:
        cnt: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        tot = [0, 0]
        for it in train:
            cnt[it.skill_id][0] += it.correct
            cnt[it.skill_id][1] += 1
            tot[0] += it.correct
            tot[1] += 1
        self.global_rate = tot[0] / tot[1]
        self.rate = {k: v[0] / v[1] for k, v in cnt.items()}

    def new_state(self) -> dict:
        return {}

    def predict(self, state: dict, skill_id: str, item_id: str) -> float:
        return self.rate.get(skill_id, self.global_rate)

    def update(self, state: dict, skill_id: str, item_id: str, correct: int) -> None:
        pass


MODELS: dict[str, Callable[[], object]] = {
    "skill_rate": SkillRate,
    "bkt": FastBKT,
    "irt": FastIRT,
    "irt_item": lambda: FastIRT(item_level=True),
}


def student_folds(interactions: Sequence[Interaction], k: int = 5,
                  seed: int = 7) -> dict[str, int]:
    students = sorted({it.student_id for it in interactions})
    rng = np.random.default_rng(seed)
    rng.shuffle(students)
    return {s: i % k for i, s in enumerate(students)}


def collect_detailed(strategy, test: Sequence[Interaction]):
    by_student: dict[str, list[Interaction]] = defaultdict(list)
    for it in test:
        by_student[it.student_id].append(it)
    y, p, g, pos, opp = [], [], [], [], []
    for k, (_sid, seq) in enumerate(by_student.items()):
        state = strategy.new_state()
        attempts: dict[str, int] = defaultdict(int)
        for i, it in enumerate(seq):
            if i > 0:
                p.append(strategy.predict(state, it.skill_id, it.item_id))
                y.append(it.correct)
                g.append(k)
                pos.append(i + 1)
                opp.append(attempts[it.skill_id] + 1)
            strategy.update(state, it.skill_id, it.item_id, it.correct)
            attempts[it.skill_id] += 1
    return (np.array(y), np.array(p, float), np.array(g), np.array(pos), np.array(opp))


def example_trajectory(bkt, irt, test: Sequence[Interaction]) -> dict:
    by_student: dict[str, list[Interaction]] = defaultdict(list)
    for it in test:
        by_student[it.student_id].append(it)
    chosen = None
    for sid, seq in by_student.items():
        if len(seq) < 40:
            continue
        positions: dict[str, list[int]] = defaultdict(list)
        for i, it in enumerate(seq):
            positions[it.skill_id].append(i)
        for sk, idx in positions.items():
            ys = [seq[i].correct for i in idx]
            if (10 <= len(ys) <= 16 and idx[0] >= 15 and 0.35 <= np.mean(ys) <= 0.75
                    and ys[0] == 0 and sum(ys[-4:]) >= 3 and sk in bkt.params
                    and bkt.params[sk][3] < 0.4 and bkt.params[sk][1] > 0.08):
                chosen = (sid, sk)
                break
        if chosen:
            break
    if chosen is None:
        return {}
    sid, sk = chosen
    seq = by_student[sid]
    sb, si = bkt.new_state(), irt.new_state()
    rows = []
    for it in seq:
        if it.skill_id == sk:
            rows.append({"y": it.correct,
                         "bkt": bkt.predict(sb, it.skill_id, it.item_id),
                         "irt": irt.predict(si, it.skill_id, it.item_id)})
        bkt.update(sb, it.skill_id, it.item_id, it.correct)
        irt.update(si, it.skill_id, it.item_id, it.correct)
    return {"student": sid, "skill": sk, "n_hist": len(seq),
            "bkt_params": list(bkt.params.get(sk)),
            "irt_ab": [irt.a.get(sk), irt.b.get(sk)], "rows": rows}


def save_data_stats(interactions: Sequence[Interaction], out_dir: Path) -> None:
    per_student: dict[str, int] = defaultdict(int)
    per_skill: dict[str, int] = defaultdict(int)
    for it in interactions:
        per_student[it.student_id] += 1
        per_skill[it.skill_id] += 1
    np.savez_compressed(out_dir / "data_stats.npz",
                        per_student=np.array(list(per_student.values())),
                        per_skill=np.array(list(per_skill.values())))


def run_crossval(interactions: Sequence[Interaction], out_dir: str | Path,
                 k: int = 5, seed: int = 7, log: Callable[[str], None] = print) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    save_data_stats(interactions, out)
    fold_of = student_folds(interactions, k=k, seed=seed)
    log(f"interactions {len(interactions)} students {len(fold_of)}")
    timing: dict[str, list[dict]] = defaultdict(list)
    for f in range(k):
        train = [it for it in interactions if fold_of[it.student_id] != f]
        test = [it for it in interactions if fold_of[it.student_id] == f]
        preds = {}
        fitted = {}
        for name, make in MODELS.items():
            model = make()
            t0 = time.time()
            model.fit(train)
            t_fit = time.time() - t0
            t0 = time.time()
            y, p, g, pos, opp = collect_detailed(model, test)
            t_eval = time.time() - t0
            timing[name].append({"fit_s": t_fit, "eval_s": t_eval, "n_updates": len(test)})
            preds[name] = p
            fitted[name] = model
            log(f"fold {f} {name}: fit {t_fit:.1f}s eval {t_eval:.1f}s n={len(p)}")
            if f == 0 and name in ("bkt", "irt", "irt_item"):
                with open(out / f"{name}_params_fold0.json", "w") as fh:
                    json.dump(model.export_params(), fh)
        np.savez_compressed(out / f"pred_fold{f}.npz", y=y, g=g, pos=pos, opp=opp, **preds)
        if f == 0:
            traj = example_trajectory(fitted["bkt"], fitted["irt"], test)
            with open(out / "trajectory.json", "w") as fh:
                json.dump(traj, fh, indent=1, default=float)
    with open(out / "timing.json", "w") as fh:
        json.dump(timing, fh, indent=1)
    log("done")
