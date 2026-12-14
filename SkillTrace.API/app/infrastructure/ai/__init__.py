from __future__ import annotations

from app.application.ai_provider import AIProvider
from app.core.config import settings

_provider: AIProvider | None = None


def get_provider() -> AIProvider:
    global _provider
    if _provider is None or _provider.name != settings.ai_provider_name:
        if settings.ai_provider_name == "anthropic":
            from .anthropic_provider import AnthropicProvider
            _provider = AnthropicProvider()
        else:
            from .offline import OfflineProvider
            _provider = OfflineProvider()
    return _provider
