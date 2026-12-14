from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ktlab.data.datasets import load_assistments
from ktlab.experiment.analysis import summarize
from ktlab.experiment.crossval import run_crossval


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True, help="ASSISTments CSV file")
    ap.add_argument("--out", default="results", help="output directory")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bootstrap", type=int, default=1000,
                    help="cluster bootstrap repetitions for confidence intervals")
    args = ap.parse_args()

    data = load_assistments(args.data)
    run_crossval(data, args.out, k=args.folds, seed=args.seed,
                 log=lambda s: print(s, flush=True))
    s = summarize(args.out, n_boot=args.bootstrap, k=args.folds)
    print("pooled ROC-AUC:", {m: round(v["auc"], 4) for m, v in s["pooled"].items()})


if __name__ == "__main__":
    main()
