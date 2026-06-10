from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import ClassVar

from triangulum.models.document import DocumentId, PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.publishing.providers.base import PublishProvider
from triangulum.publishing.renderer import render_html


class HtmlPublisher(PublishProvider):
    name: ClassVar[str] = "html"
    output_format: ClassVar[OutputFormat] = OutputFormat.HTML

    def render(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec,
    ) -> PublishedDocument:
        start = time.monotonic()
        html = render_html(doc, spec, custom_templates_dir=spec.template_path)
        output_path.write_text(html, encoding="utf-8")
        elapsed = time.monotonic() - start
        return PublishedDocument(
            id=doc.id,
            translated=doc,
            format=OutputFormat.HTML,
            output_path=output_path,
            size_bytes=output_path.stat().st_size,
            publisher=self.name,
            spec=spec,
            publish_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )
