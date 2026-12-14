from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence


@dataclass(frozen=True)
class Interaction:
    student_id: str
    skill_id: str
    item_id: str
    correct: int


class KnowledgeTracingStrategy(Protocol):

    name: str

    def fit(self, interactions: Sequence[Interaction]) -> None:
        ...

    def new_state(self) -> dict:
        ...

    def predict(self, state: dict, skill_id: str, item_id: str) -> float:
        ...

    def update(self, state: dict, skill_id: str, item_id: str, correct: int) -> None:
        ...
