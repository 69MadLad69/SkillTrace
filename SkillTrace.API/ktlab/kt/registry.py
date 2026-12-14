from __future__ import annotations

from .base import KnowledgeTracingStrategy
from .bkt import BKTStrategy
from .irt import IRTStrategy

_BUILDERS = {
    "bkt": lambda **kw: BKTStrategy(**kw),
    "irt": lambda **kw: IRTStrategy(**kw),
}


def available() -> list[str]:
    return list(_BUILDERS)


def make_strategy(name: str, **kwargs) -> KnowledgeTracingStrategy:
    key = name.lower()
    if key not in _BUILDERS:
        raise ValueError(f"Unknown strategy '{name}'. Available: {available()}")
    return _BUILDERS[key](**kwargs)
