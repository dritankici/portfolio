from __future__ import annotations

from triangulum.translation.providers.base import TranslationProvider


class ProviderRouter:
    """Select the appropriate translation provider for a given request."""

    def __init__(self, providers: dict[str, TranslationProvider]) -> None:
        self._providers = providers

    def select(
        self,
        source_language: str,
        target_language: str,
        preferred: str | None = None,
    ) -> TranslationProvider:
        if preferred and preferred in self._providers:
            provider = self._providers[preferred]
            if provider.is_available():
                return provider

        # Fall through providers in registration order
        for provider in self._providers.values():
            if provider.is_available():
                return provider

        raise RuntimeError("No translation providers available")
