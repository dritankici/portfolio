from __future__ import annotations

from typing import ClassVar

from triangulum.translation.providers.base import TranslationError, TranslationProvider


class LibreTranslateProvider(TranslationProvider):
    name: ClassVar[str] = "libretranslate"

    def __init__(self, url: str = "http://localhost:5000", api_key: str | None = None) -> None:
        self._url = url.rstrip("/")
        self._api_key = api_key

    async def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
        context: str | None = None,
    ) -> tuple[str, float | None]:
        import httpx

        payload: dict[str, str] = {
            "q": text,
            "source": source_language if source_language != "auto" else "auto",
            "target": target_language,
            "format": "text",
        }
        if self._api_key:
            payload["api_key"] = self._api_key

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(f"{self._url}/translate", json=payload)
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                raise TranslationError(f"LibreTranslate HTTP {e.response.status_code}: {e.response.text}") from e
            except httpx.RequestError as e:
                raise TranslationError(f"LibreTranslate connection error: {e}") from e

        data = response.json()
        translated = data.get("translatedText", "")
        return translated, None
