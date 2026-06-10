from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone

import structlog

from triangulum.config.settings import get_settings
from triangulum.models.document import DigitalisedDocument, DocumentId, TranslatedDocument
from triangulum.models.translation import TranslationUnit
from triangulum.translation.glossary import GlossaryManager
from triangulum.translation.memory import TranslationMemory
from triangulum.translation.providers.base import TranslationProvider
from triangulum.translation.router import ProviderRouter

log = structlog.get_logger()


class TranslationPipeline:
    def __init__(
        self,
        providers: dict[str, TranslationProvider] | None = None,
        use_memory: bool | None = None,
        use_glossary: bool | None = None,
    ) -> None:
        settings = get_settings()
        self._providers = providers or self._default_providers(settings)
        self._router = ProviderRouter(self._providers)
        self._use_memory = use_memory if use_memory is not None else settings.translation.use_memory
        self._use_glossary = use_glossary if use_glossary is not None else settings.translation.use_glossary

        mem_path = settings.translation.memory_db_path
        self._memory = TranslationMemory(mem_path) if self._use_memory else None

        glossary_dir = settings.translation.glossary_dir
        self._glossary_mgr = GlossaryManager(glossary_dir) if self._use_glossary else None

    @staticmethod
    def _default_providers(settings: "triangulum.config.settings.TriangulumSettings") -> dict[str, TranslationProvider]:  # noqa: F821
        from triangulum.config.settings import TriangulumSettings
        from triangulum.translation.providers.llm import LlmProvider

        providers: dict[str, TranslationProvider] = {}

        if settings.deepl.has_key():
            from triangulum.translation.providers.deepl import DeepLProvider

            providers["deepl"] = DeepLProvider(
                api_key=settings.deepl.api_key.get_secret_value(),
                free_tier=settings.deepl.free_tier,
            )

        llm_key = settings.llm.api_key.get_secret_value() if settings.llm.api_key else None
        providers["llm"] = LlmProvider(
            model=settings.llm.model,
            api_key=llm_key,
            temperature=settings.llm.temperature,
            max_tokens=settings.llm.max_tokens,
            system_prompt=settings.llm.system_prompt,
        )

        return providers

    def run(
        self,
        doc: DigitalisedDocument,
        target_language: str,
        source_language: str | None = None,
        preferred_provider: str | None = None,
    ) -> TranslatedDocument:
        return asyncio.run(
            self._run_async(doc, target_language, source_language, preferred_provider)
        )

    async def _run_async(
        self,
        doc: DigitalisedDocument,
        target_language: str,
        source_language: str | None,
        preferred_provider: str | None,
    ) -> TranslatedDocument:
        src_lang = source_language or doc.raw.source_language.value
        if src_lang == "auto":
            src_lang = "en"  # fallback; real detection can be added later

        log.info("translation.start", target=target_language, pages=doc.page_count)
        start = time.monotonic()

        provider = self._router.select(src_lang, target_language, preferred_provider)
        glossary = (
            self._glossary_mgr.load(src_lang, target_language) if self._glossary_mgr else {}
        )

        all_blocks = doc.get_all_blocks_flat()
        texts = [block.text for _, block in all_blocks]

        units: list[TranslationUnit] = []
        tm_hits = 0

        # TM lookup first
        pending_indices: list[int] = []
        pending_texts: list[str] = []

        for i, (_, block) in enumerate(all_blocks):
            if self._memory:
                cached = self._memory.lookup(block.text, src_lang, target_language)
                if cached:
                    tm_hits += 1
                    units.append(
                        TranslationUnit(
                            block_id=block.id,
                            source_text=block.text,
                            translated_text=cached,
                            source_language=src_lang,
                            target_language=target_language,
                            provider=provider.name,
                            from_memory=True,
                        )
                    )
                    continue
            pending_indices.append(i)
            pending_texts.append(block.text)

        # Translate pending in batch
        if pending_texts:
            results = await provider.translate_batch(
                pending_texts, src_lang, target_language, glossary=glossary or None
            )
            for idx, (translated, confidence) in zip(pending_indices, results):
                _, block = all_blocks[idx]
                if self._memory:
                    self._memory.store(block.text, translated, src_lang, target_language, provider.name)
                units.append(
                    TranslationUnit(
                        block_id=block.id,
                        source_text=block.text,
                        translated_text=translated,
                        source_language=src_lang,
                        target_language=target_language,
                        provider=provider.name,
                        confidence=confidence,
                        from_memory=False,
                        glossary_terms_applied=list(glossary.keys()) if glossary else [],
                    )
                )

        # Sort units back to original block order
        block_order = {block.id: i for i, (_, block) in enumerate(all_blocks)}
        units.sort(key=lambda u: block_order.get(u.block_id, 0))

        elapsed = time.monotonic() - start
        log.info("translation.complete", units=len(units), tm_hits=tm_hits, duration_s=round(elapsed, 2))

        return TranslatedDocument(
            id=doc.id,
            digitalised=doc,
            target_language=target_language,
            units=units,
            translation_provider=provider.name,
            translation_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )
