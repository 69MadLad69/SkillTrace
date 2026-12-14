from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import (accuracy_score, f1_score, log_loss, precision_score,
                             recall_score, roc_auc_score)

MODELS = ["skill_rate", "bkt", "irt", "irt_item"]
PAIRS = [("irt", "bkt"), ("irt_item", "bkt"), ("irt_item", "irt"), ("bkt", "skill_rate")]
HISTORY_BINS = [(2, 5), (6, 10), (11, 20), (21, 50), (51, 100), (101, 10**9)]
ATTEMPT_BINS = [(1, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 10**9)]


def metrics(y: np.ndarray, p: np.ndarray) -> dict:
    yh = (p >= 0.5).astype(int)
    return dict(auc=float(roc_auc_score(y, p)), acc=float(accuracy_score(y, yh)),
                prec=float(precision_score(y, yh, zero_division=0)),
                rec=float(recall_score(y, yh, zero_division=0)),
                f1=float(f1_score(y, yh, zero_division=0)),
                spec=float(((yh == 0) & (y == 0)).sum() / max((y == 0).sum(), 1)),
                rmse=float(np.sqrt(np.mean((p - y) ** 2))),
                logloss=float(log_loss(y, np.clip(p, 1e-6, 1 - 1e-6))))


def load_folds(results_dir: str | Path, k: int = 5) -> list:
    return [np.load(Path(results_dir) / f"pred_fold{f}.npz") for f in range(k)]


def pooled_arrays(folds: list):
    y = np.concatenate([F["y"] for F in folds])
    off, gs = 0, []
    for F in folds:
        gs.append(F["g"] + off)
        off += F["g"].max() + 1
    g = np.concatenate(gs)
    pos = np.concatenate([F["pos"] for F in folds])
    opp = np.concatenate([F["opp"] for F in folds])
    P = {m: np.concatenate([F[m] for F in folds]) for m in MODELS}
    return y, g, pos, opp, P


def bootstrap_auc(y, g, P, n_boot: int = 1000, seed: int = 7):
    rng = np.random.default_rng(seed)
    order = np.argsort(g, kind="stable")
    bounds = np.searchsorted(g[order], np.arange(g.max() + 2))
    lens = bounds[1:] - bounds[:-1]
    n_g = g.max() + 1
    boot = {m: [] for m in MODELS}
    diff = {p: [] for p in PAIRS}
    for _ in range(n_boot):
        pick = rng.integers(0, n_g, n_g)
        ix = np.concatenate([order[bounds[j]:bounds[j + 1]] for j in pick if lens[j]])
        yb = y[ix]
        auc = {m: roc_auc_score(yb, P[m][ix]) for m in MODELS}
        for m in MODELS:
            boot[m].append(auc[m])
        for a, b in PAIRS:
            diff[(a, b)].append(auc[a] - auc[b])
    return boot, diff


def auc_by_bins(y, P, arr, bins) -> list[dict]:
    rows = []
    for lo, hi in bins:
        mk = (arr >= lo) & (arr <= hi)
        rows.append({"bin": [lo, hi], "n": int(mk.sum()), "share_correct": float(y[mk].mean()),
                     **{m: float(roc_auc_score(y[mk], P[m][mk])) for m in MODELS}})
    return rows


def calibration(y, P) -> dict:
    edges = np.linspace(0, 1, 11)
    out = {}
    for m in ["bkt", "irt", "irt_item"]:
        idx = np.clip(np.digitize(P[m], edges) - 1, 0, 9)
        out[m] = [{"bin": int(b), "n": int((idx == b).sum()),
                   "mean_p": float(P[m][idx == b].mean()) if (idx == b).any() else None,
                   "obs": float(y[idx == b].mean()) if (idx == b).any() else None}
                  for b in range(10)]
    return out


def summarize(results_dir: str | Path, n_boot: int = 1000, k: int = 5) -> dict:
    results_dir = Path(results_dir)
    folds = load_folds(results_dir, k)
    per_fold = {m: [metrics(F["y"], F[m]) for F in folds] for m in MODELS}
    y, g, pos, opp, P = pooled_arrays(folds)
    pooled = {m: metrics(y, P[m]) for m in MODELS}
    boot, diff = bootstrap_auc(y, g, P, n_boot=n_boot)
    summary = {
        "n_predictions": int(len(y)), "n_students_scored": int(g.max() + 1),
        "share_correct": float(y.mean()),
        "majority_acc_per_fold": [float(F["y"].mean()) for F in folds],
        "per_fold": per_fold,
        "mean_sd": {m: {key: [float(np.mean([r[key] for r in per_fold[m]])),
                              float(np.std([r[key] for r in per_fold[m]], ddof=1))]
                        for key in per_fold[m][0]} for m in MODELS},
        "pooled": pooled,
        "auc_ci95": {m: np.percentile(boot[m], [2.5, 97.5]).tolist() for m in MODELS},
        "auc_diff_ci95": {f"{a}-{b}": [pooled[a]["auc"] - pooled[b]["auc"],
                                       *np.percentile(diff[(a, b)], [2.5, 97.5]).tolist()]
                          for a, b in PAIRS},
        "e3_by_history": auc_by_bins(y, P, pos, HISTORY_BINS),
        "e3_by_opportunity": auc_by_bins(y, P, opp, ATTEMPT_BINS),
        "calibration": calibration(y, P),
    }
    with open(results_dir / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    return summary
