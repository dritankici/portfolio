"""Provider contract tests — any TranslationProvider must satisfy these."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from triangulum.translation.providers.base import TranslationProvider


class MockProvider(TranslationProvider):
    name = "mock"

    async def translate(self, text, source_language, target_language, *, glossary=None, context=None):
        return (f"[{target_language}] {text}", 0.99)


@pytest.fixture()
def provider() -> MockProvider:
    return MockProvider()


@pytest.mark.asyncio
async def test_translate_returns_string(provider: MockProvider):
    result, conf = await provider.translate("Hello", "en", "de")
    assert isinstance(result, str)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_translate_batch_length_matches(provider: MockProvider):
    texts = ["Hello", "World", "Test"]
    results = await provider.translate_batch(texts, "en", "de")
    assert len(results) == len(texts)
    for text, conf in results:
        assert isinstance(text, str)


@pytest.mark.asyncio
async def test_empty_string_handled(provider: MockProvider):
    result, _ = await provider.translate("", "en", "de")
    assert isinstance(result, str)


def test_is_available_default(provider: MockProvider):
    assert provider.is_available() is True
