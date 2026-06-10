from __future__ import annotations

import time
from pathlib import Path

import structlog

from triangulum.config.settings import get_settings
from triangulum.models.document import PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.publishing.providers.base import PublishProvider

log = structlog.get_logger()


class PublishingPipeline:
    def __init__(self, providers: dict[OutputFormat, PublishProvider] | None = None) -> None:
        self._providers = providers or self._default_providers()

    @staticmethod
    def _default_providers() -> dict[OutputFormat, PublishProvider]:
        from triangulum.publishing.providers.docx import DocxPublisher
        from triangulum.publishing.providers.epub import EpubPublisher
        from triangulum.publishing.providers.html import HtmlPublisher
        from triangulum.publishing.providers.pdf import PdfPublisher

        return {
            OutputFormat.HTML: HtmlPublisher(),
            OutputFormat.PDF: PdfPublisher(),
            OutputFormat.EPUB: EpubPublisher(),
            OutputFormat.DOCX: DocxPublisher(),
        }

    def run(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec | None = None,
    ) -> PublishedDocument:
        if spec is None:
            settings = get_settings()
            spec = PublishSpec(
                format=settings.publishing.default_format,
                page_size=settings.publishing.page_size,
                font_family=settings.publishing.font_family,
                css_override_path=settings.publishing.css_override_path,
            )

        fmt = spec.format
        provider = self._providers.get(fmt)
        if provider is None:
            raise ValueError(f"No publisher registered for format: {fmt}")
        if not provider.is_available():
            raise RuntimeError(f"Publisher '{provider.name}' is not available in this environment")

        log.info("publishing.start", format=fmt.value, provider=provider.name)
        start = time.monotonic()
        result = provider.render(doc, output_path, spec=spec)
        elapsed = time.monotonic() - start
        log.info("publishing.complete", output=str(output_path), size_bytes=result.size_bytes, duration_s=round(elapsed, 2))
        return result
