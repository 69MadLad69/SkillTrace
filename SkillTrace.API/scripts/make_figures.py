from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ktlab.experiment.plots import make_all


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", default="results", help="directory with experiment results")
    ap.add_argument("--out", default="figures", help="directory for PNG files")
    args = ap.parse_args()
    for path in make_all(args.results, args.out):
        print(path)


if __name__ == "__main__":
    main()
