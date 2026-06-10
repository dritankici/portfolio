from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar


class TranslationError(Exception):
    pass


class TranslationProvider(ABC):
    name: ClassVar[str]
    supported_pairs: ClassVar[frozenset[tuple[str, str]] | None] = None

    @abstractmethod
    async def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
        context: str | None = None,
    ) -> tuple[str, float | None]:
        """Return (translated_text, confidence_or_None)."""

    async def translate_batch(
        self,
        texts: list[str],
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
    ) -> list[tuple[str, float | None]]:
        results = []
        for text in texts:
            result = await self.translate(text, source_language, target_language, glossary=glossary)
            results.append(result)
        return results

    def is_available(self) -> bool:
        return True
