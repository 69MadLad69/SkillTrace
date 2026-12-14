from __future__ import annotations

import asyncio
import os

from starlette.concurrency import run_in_threadpool

from app.application.dto import ComparisonResultOut, ComparisonRowOut

_cache: ComparisonResultOut | None = None
_task: "asyncio.Task | None" = None
_error: str | None = None
_lock = asyncio.Lock()


def _resolve_csv(path: str) -> str | None:
    import glob
    import os

    if not path:
        return None
    if os.path.isfile(path):
        return path
    if os.path.isdir(path):
        csvs = sorted(glob.glob(os.path.join(path, "**", "*.csv"), recursive=True),
                      key=os.path.getsize, reverse=True)
        return csvs[0] if csvs else None
    return None


def _pending_source() -> str:
    from app.core.config import settings

    csv_path = _resolve_csv(settings.assistments_csv)
    if csv_path:
        return f"ASSISTments ({os.path.basename(csv_path)})"
    return "synthetic (BKT-generated)"


def _compute() -> ComparisonResultOut:
    from ktlab.kt import make_strategy
    from ktlab.data.datasets import load_assistments, make_synthetic, student_level_split
    from ktlab.experiment.evaluate import evaluate
    from app.core.config import settings

    csv_path = _resolve_csv(settings.assistments_csv)
    if csv_path:
        max_rows = settings.research_max_rows or None
        data = load_assistments(csv_path, max_rows=max_rows)
        source = f"ASSISTments ({os.path.basename(csv_path)})"
    else:
        data = make_synthetic(n_students=300, seed=7)
        source = "synthetic (BKT-generated)"

    train, test = student_level_split(data, test_frac=0.3, seed=7)
    rows: list[ComparisonRowOut] = []
    for name in ("bkt", "irt"):
        mx, _yt, _yp = evaluate(make_strategy(name), train, test)
        rows.append(ComparisonRowOut(strategy=mx.strategy, nPredictions=mx.n_predictions,
                                     accuracy=mx.accuracy, rocAuc=mx.roc_auc,
                                     precision=mx.precision, recall=mx.recall, f1=mx.f1))
    return ComparisonResultOut(
        source=source,
        nStudents=len({i.student_id for i in data}), interactions=len(data), rows=rows)


async def _run() -> None:
    global _cache, _error
    try:
        _cache = await run_in_threadpool(_compute)
    except Exception as exc:
        _error = str(exc)


async def comparison() -> ComparisonResultOut:
    global _task, _error
    if _cache is not None:
        return _cache
    async with _lock:
        if _error is not None:
            err, _error = _error, None
            _task = None
            raise RuntimeError(err)
        if _cache is not None:
            return _cache
        if _task is None or _task.done():
            _task = asyncio.create_task(_run())
    return ComparisonResultOut(source=_pending_source(), nStudents=0,
                               interactions=0, rows=[], status="pending")
