from __future__ import annotations

import json
import sys

import pandas as pd

KEEP = ["user_id", "skill_id", "problem_id", "correct", "start_time", "original", "problem_log_id"]


def main(path: str) -> None:
    header = pd.read_csv(path, nrows=0, encoding="latin-1")
    cols = [c for c in KEEP if c in header.columns]
    missing = set(KEEP) - set(cols)
    if {"user_id", "skill_id", "correct"} - set(cols):
        sys.exit(f"Не знайдено обов'язкових колонок. Є: {list(header.columns)}")
    print("Колонки:", cols, "| відсутні:", sorted(missing) or "-")

    parts, n_raw, n_noskill, n_nonbinary = [], 0, 0, 0
    for chunk in pd.read_csv(path, usecols=cols, encoding="latin-1",
                             low_memory=False, chunksize=500_000):
        n_raw += len(chunk)
        n_noskill += int(chunk["skill_id"].isna().sum())
        chunk = chunk[chunk["skill_id"].notna()].copy()
        chunk["correct"] = pd.to_numeric(chunk["correct"], errors="coerce")
        n_nonbinary += int((~chunk["correct"].isin([0, 1])).sum())
        if "start_time" in chunk:
            ts = pd.to_datetime(chunk["start_time"], errors="coerce")
            chunk["start_time"] = ((ts - pd.Timestamp("1970-01-01")) // pd.Timedelta(seconds=1)
                                   ).fillna(-1).astype("int64")
        parts.append(chunk)
        print(f"  прочитано {n_raw:,} рядків", flush=True)

    df = pd.concat(parts, ignore_index=True)
    sort_cols = ["user_id"] + [c for c in ("start_time", "problem_log_id") if c in df]
    df = df.sort_values(sort_cols, kind="stable")
    for c in ("skill_id", "problem_id", "user_id", "original"):
        if c in df:
            df[c] = df[c].astype("int64")

    df.to_csv("assist2012_compact.csv.xz", index=False, compression={"method": "xz", "preset": 6})
    stats = {"source": path, "raw_rows": n_raw, "rows_without_skill": n_noskill,
             "rows_with_skill": len(df), "non_binary_correct": n_nonbinary,
             "students": int(df["user_id"].nunique()), "skills": int(df["skill_id"].nunique()),
             "problems": int(df["problem_id"].nunique()) if "problem_id" in df else None}
    with open("assist2012_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print("Готово: assist2012_compact.csv.xz, assist2012_stats.json")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
