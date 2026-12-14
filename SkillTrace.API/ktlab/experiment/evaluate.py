from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, asdict

import numpy as np
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)

from ..kt.base import Interaction, KnowledgeTracingStrategy


@dataclass
class Metrics:
    strategy: str
    n_predictions: int
    accuracy: float
    roc_auc: float
    precision: float
    recall: float
    f1: float


def _collect_predictions(strategy: KnowledgeTracingStrategy,
                         test: list[Interaction]) -> tuple[np.ndarray, np.ndarray]:
    by_student: dict[str, list[Interaction]] = defaultdict(list)
    for it in test:
        by_student[it.student_id].append(it)

    y_true: list[int] = []
    y_prob: list[float] = []
    for _sid, seq in by_student.items():
        state = strategy.new_state()
        for i, it in enumerate(seq):
            if i > 0:
                y_prob.append(strategy.predict(state, it.skill_id, it.item_id))
                y_true.append(it.correct)
            strategy.update(state, it.skill_id, it.item_id, it.correct)
    return np.array(y_true), np.array(y_prob)


def evaluate(strategy: KnowledgeTracingStrategy, train: list[Interaction],
             test: list[Interaction]) -> tuple[Metrics, np.ndarray, np.ndarray]:
    strategy.fit(train)
    y_true, y_prob = _collect_predictions(strategy, test)
    y_pred = (y_prob >= 0.5).astype(int)

    try:
        auc = float(roc_auc_score(y_true, y_prob))
    except ValueError:
        auc = float("nan")

    m = Metrics(
        strategy=strategy.name,
        n_predictions=int(len(y_true)),
        accuracy=float(accuracy_score(y_true, y_pred)),
        roc_auc=auc,
        precision=float(precision_score(y_true, y_pred, zero_division=0)),
        recall=float(recall_score(y_true, y_pred, zero_division=0)),
        f1=float(f1_score(y_true, y_pred, zero_division=0)),
    )
    return m, y_true, y_prob


def metrics_to_dict(m: Metrics) -> dict:
    return asdict(m)


def roc_points(y_true: np.ndarray, y_prob: np.ndarray):
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    return fpr, tpr
