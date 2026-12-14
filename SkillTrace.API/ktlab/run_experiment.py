from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .data.datasets import (load_assistments, make_synthetic, student_level_split)
from .experiment.evaluate import evaluate, metrics_to_dict, roc_points
from .kt.registry import make_strategy


def main() -> None:
    ap = argparse.ArgumentParser(description="Compare BKT and IRT on next-response prediction.")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--data", help="Path to an ASSISTments-style CSV.")
    src.add_argument("--synthetic", action="store_true", help="Use the synthetic generator.")
    ap.add_argument("--out", default="results", help="Output directory.")
    ap.add_argument("--test-frac", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--irt-item-level", action="store_true",
                    help="IRT difficulty per problem instead of per skill.")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    if args.synthetic:
        interactions = make_synthetic(seed=args.seed)
        source = "synthetic (BKT-generated)"
    else:
        interactions = load_assistments(args.data)
        source = os.path.basename(args.data)

    train, test = student_level_split(interactions, test_frac=args.test_frac, seed=args.seed)
    n_students = len({i.student_id for i in interactions})
    print(f"Source: {source}")
    print(f"Interactions: {len(interactions):,} | students: {n_students:,} | "
          f"skills: {len({i.skill_id for i in interactions}):,}")
    print(f"Split (by student): train={len(train):,}  test={len(test):,}")

    strategies = [
        ("bkt", make_strategy("bkt")),
        ("irt", make_strategy("irt", item_level=args.irt_item_level)),
    ]

    rows = []
    roc_data = {}
    for _name, strat in strategies:
        m, y_true, y_prob = evaluate(strat, train, test)
        rows.append(metrics_to_dict(m))
        roc_data[strat.name] = roc_points(y_true, y_prob)
        print(f"\n[{strat.name.upper()}]  n={m.n_predictions:,}  "
              f"acc={m.accuracy:.3f}  auc={m.roc_auc:.3f}  "
              f"prec={m.precision:.3f}  rec={m.recall:.3f}  f1={m.f1:.3f}")

    df = pd.DataFrame(rows)[
        ["strategy", "n_predictions", "accuracy", "roc_auc", "precision", "recall", "f1"]
    ]
    csv_path = os.path.join(args.out, "metrics.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nSaved {csv_path}")
    with open(os.path.join(args.out, "run.json"), "w") as f:
        json.dump({"source": source, "n_students": n_students,
                   "interactions": len(interactions), "metrics": rows}, f, indent=2)

    plt.figure(figsize=(5, 5))
    for name, (fpr, tpr) in roc_data.items():
        auc = next(r["roc_auc"] for r in rows if r["strategy"] == name)
        plt.plot(fpr, tpr, label=f"{name.upper()} (AUC={auc:.3f})")
    plt.plot([0, 1], [0, 1], "--", color="gray", linewidth=0.8)
    plt.xlabel("False positive rate")
    plt.ylabel("True positive rate")
    plt.title("ROC — next-response prediction")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(args.out, "roc.png"), dpi=130)
    plt.close()

    metrics = ["accuracy", "roc_auc", "precision", "recall", "f1"]
    import numpy as np
    x = np.arange(len(metrics))
    width = 0.38
    plt.figure(figsize=(7, 4))
    for i, r in enumerate(rows):
        plt.bar(x + (i - 0.5) * width, [r[m] for m in metrics], width, label=r["strategy"].upper())
    plt.xticks(x, [m.replace("roc_auc", "AUC").capitalize() for m in metrics])
    plt.ylim(0, 1)
    plt.ylabel("Score")
    plt.title("BKT vs IRT")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(args.out, "bars.png"), dpi=130)
    plt.close()
    print(f"Saved {os.path.join(args.out, 'roc.png')} and bars.png")


if __name__ == "__main__":
    main()
