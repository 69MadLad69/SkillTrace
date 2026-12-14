from __future__ import annotations

from app.core.config import settings


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return int(len(text) / settings.ai_chars_per_token) + 1


def max_input_chars() -> int:
    return int(settings.ai_max_input_tokens * settings.ai_chars_per_token)


def clamp_material(material: str, reserve_tokens: int = 2_000) -> str:
    budget_tokens = max(1_000, settings.ai_max_input_tokens - reserve_tokens)
    budget_chars = int(budget_tokens * settings.ai_chars_per_token)
    text = (material or "").strip()
    if len(text) <= budget_chars:
        return text
    cut = text.rfind(" ", 0, budget_chars)
    return text[: cut if cut > budget_chars * 0.8 else budget_chars]


def within_budget(material: str, reserve_tokens: int = 2_000) -> bool:
    return estimate_tokens(material) + reserve_tokens <= settings.ai_max_input_tokens
