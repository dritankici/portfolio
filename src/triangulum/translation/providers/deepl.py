from __future__ import annotations

from typing import ClassVar

from triangulum.translation.providers.base import TranslationError, TranslationProvider


class DeepLProvider(TranslationProvider):
    name: ClassVar[str] = "deepl"

    def __init__(self, api_key: str, free_tier: bool = False) -> None:
        if not api_key:
            raise TranslationError("DeepL API key is required")
        import deepl

        server_url = "https://api-free.deepl.com" if free_tier else None
        self._client = deepl.Translator(api_key, server_url=server_url)

    async def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
        context: str | None = None,
    ) -> tuple[str, float | None]:
        import asyncio

        return await asyncio.to_thread(
            self._translate_sync, text, source_language, target_language, glossary
        )

    def _translate_sync(
        self,
        text: str,
        source_language: str,
        target_language: str,
        glossary: dict[str, str] | None,
    ) -> tuple[str, float | None]:
        import deepl

        src = None if source_language == "auto" else source_language.upper()
        tgt = target_language.upper()

        try:
            result = self._client.translate_text(text, source_lang=src, target_lang=tgt)
        except deepl.DeepLException as e:
            raise TranslationError(f"DeepL error: {e}") from e

        if isinstance(result, list):
            translated = " ".join(r.text for r in result)
        else:
            translated = result.text

        return translated, None

    async def translate_batch(
        self,
        texts: list[str],
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
    ) -> list[tuple[str, float | None]]:
        import asyncio
        import deepl

        src = None if source_language == "auto" else source_language.upper()
        tgt = target_language.upper()

        def _batch() -> list[tuple[str, float | None]]:
            try:
                results = self._client.translate_text(texts, source_lang=src, target_lang=tgt)
            except deepl.DeepLException as e:
                raise TranslationError(f"DeepL batch error: {e}") from e
            if not isinstance(results, list):
                results = [results]
            return [(r.text, None) for r in results]

        return await asyncio.to_thread(_batch)

    def is_available(self) -> bool:
        try:
            import deepl  # noqa: F401

            return True
        except ImportError:
            return False
