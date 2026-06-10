from __future__ import annotations

from typing import ClassVar

from triangulum.translation.providers.base import TranslationError, TranslationProvider

_DEFAULT_SYSTEM = (
    "You are a professional translator. "
    "Translate the given text accurately, preserving tone, formatting, and meaning. "
    "Return only the translated text, nothing else."
)


class LlmProvider(TranslationProvider):
    name: ClassVar[str] = "llm"

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: str | None = None,
        temperature: float = 0.1,
        max_tokens: int = 4000,
        system_prompt: str | None = None,
    ) -> None:
        self._model = model
        self._api_key = api_key
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._system = system_prompt or _DEFAULT_SYSTEM

    async def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
        *,
        glossary: dict[str, str] | None = None,
        context: str | None = None,
    ) -> tuple[str, float | None]:
        import litellm

        user_msg = f"Translate from {source_language} to {target_language}:\n\n{text}"
        if glossary:
            terms = "\n".join(f"- {src} → {tgt}" for src, tgt in glossary.items())
            user_msg = f"Use these terms:\n{terms}\n\n{user_msg}"
        if context:
            user_msg = f"Context: {context}\n\n{user_msg}"

        kwargs: dict = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": self._system},
                {"role": "user", "content": user_msg},
            ],
            "temperature": self._temperature,
            "max_tokens": self._max_tokens,
        }
        if self._api_key:
            kwargs["api_key"] = self._api_key

        try:
            response = await litellm.acompletion(**kwargs)
        except Exception as e:
            raise TranslationError(f"LLM provider error: {e}") from e

        translated = response.choices[0].message.content or ""
        return translated.strip(), None
