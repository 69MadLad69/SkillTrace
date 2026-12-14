from __future__ import annotations

import argparse
from collections import defaultdict

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, f1_score, log_loss, precision_score,
                             recall_score, roc_auc_score)

from ktlab.data.datasets import load_assistments, student_level_split
from ktlab.experiment.evaluate import _collect_predictions
from ktlab.kt import make_strategy

SKILL_COLS = ["skill_id", "skill", "skillName", "skill_name", "KC(Default)"]


def max_rows_default():
    try:
        from app.core.config import settings
        return settings.research_max_rows or None
    except Exception:
        return 300_000


def groups_for(test):
    by_student = defaultdict(list)
    for it in test:
        by_student[it.student_id].append(it)
    g = []
    for k, (_sid, seq) in enumerate(by_student.items()):
        g.extend([k] * (len(seq) - 1))
    return np.array(g)


def threshold_metrics(y, p):
    yhat = (p >= 0.5).astype(int)
    return dict(acc=accuracy_score(y, yhat),
                prec=precision_score(y, yhat, zero_division=0),
                rec=recall_score(y, yhat, zero_division=0),
                f1=f1_score(y, yhat, zero_division=0),
                spec=((yhat == 0) & (y == 0)).sum() / max((y == 0).sum(), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--max-rows", type=int, default=None)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    max_rows = a.max_rows if a.max_rows is not None else max_rows_default()

    raw = pd.read_csv(a.csv, encoding="latin-1", low_memory=False, nrows=max_rows)
    skill_col = next((c for c in SKILL_COLS if c in raw.columns), None)
    n_raw = len(raw)
    n_noskill = int(raw[skill_col].isna().sum()) if skill_col else -1
    del raw

    data = load_assistments(a.csv, max_rows=max_rows)
    students = {it.student_id for it in data}
    skills = {it.skill_id for it in data}
    items = {it.item_id for it in data}
    train, test = student_level_split(data, test_frac=0.3, seed=7)
    test_students = {it.student_id for it in test}

    preds = {}
    for name in ("bkt", "irt"):
        s = make_strategy(name)
        s.fit(train)
        y, p = _collect_predictions(s, test)
        preds[name] = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=int)
    g = groups_for(test)
    assert len(g) == len(y), "порядок прогнозів не збігся з групуванням за студентами"

    rng = np.random.default_rng(7)
    idx_by_g = [np.flatnonzero(g == k) for k in range(g.max() + 1)]
    n_g = len(idx_by_g)
    boot = {"bkt": [], "irt": [], "diff": []}
    for _ in range(a.boot):
        pick = rng.integers(0, n_g, n_g)
        ix = np.concatenate([idx_by_g[k] for k in pick])
        yb = y[ix]
        if yb.min() == yb.max():
            continue
        ab = roc_auc_score(yb, preds["bkt"][ix])
        ai = roc_auc_score(yb, preds["irt"][ix])
        boot["bkt"].append(ab); boot["irt"].append(ai); boot["diff"].append(ai - ab)
    ci = {k: np.percentile(v, [2.5, 97.5]) for k, v in boot.items()}

    base = y.mean()
    f1_base = 2 * base / (1 + base)
    print("\n================ ПІДСУМОК ================")
    print(f"max_rows: {max_rows}; сирих рядків прочитано: {n_raw}; без навички: {n_noskill}")
    print(f"після фільтрації: відповідей {len(data)}, студентів {len(students)}, "
          f"навичок {len(skills)}, задач {len(items)}")
    print(f"тест: студентів {len(test_students)}, відповідей {len(test)}, прогнозів {len(y)}")
    print(f"частка правильних у тесті: {base:.4f}")
    print(f"Мажоритарний: Acc {base:.3f} AUC 0.500 Prec {base:.3f} Rec 1.000 F1 {f1_base:.3f}")
    for name in ("bkt", "irt"):
        p = preds[name]; m = threshold_metrics(y, p)
        rmse = float(np.sqrt(np.mean((p - y) ** 2)))
        print(f"{name.upper()}: Acc {m['acc']:.3f} AUC {roc_auc_score(y, p):.3f} "
              f"[{ci[name][0]:.3f}; {ci[name][1]:.3f}] Prec {m['prec']:.3f} Rec {m['rec']:.3f} "
              f"F1 {m['f1']:.3f} Spec {m['spec']:.3f} RMSE {rmse:.3f} "
              f"LogLoss {log_loss(y, np.clip(p, 1e-6, 1 - 1e-6)):.3f}")
    d = roc_auc_score(y, preds["irt"]) - roc_auc_score(y, preds["bkt"])
    print(f"ΔAUC (IRT − BKT): {d:.4f}, 95 % ДІ [{ci['diff'][0]:.4f}; {ci['diff'][1]:.4f}] "
          f"({len(boot['diff'])} бутстреп-вибірок)")
    print("==========================================")


if __name__ == "__main__":
    main()
