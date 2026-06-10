from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import ClassVar

from triangulum.models.document import PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.publishing.providers.base import PublishProvider
from triangulum.publishing.renderer import render_html


class PdfPublisher(PublishProvider):
    name: ClassVar[str] = "weasyprint"
    output_format: ClassVar[OutputFormat] = OutputFormat.PDF

    def render(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec,
    ) -> PublishedDocument:
        from weasyprint import HTML

        start = time.monotonic()
        html_content = render_html(doc, spec, custom_templates_dir=spec.template_path)

        css_str: str | None = None
        if spec.css_override_path and spec.css_override_path.exists():
            css_str = spec.css_override_path.read_text()

        html_doc = HTML(string=html_content)
        if css_str:
            from weasyprint import CSS

            html_doc.write_pdf(str(output_path), stylesheets=[CSS(string=css_str)])
        else:
            html_doc.write_pdf(str(output_path))

        elapsed = time.monotonic() - start
        return PublishedDocument(
            id=doc.id,
            translated=doc,
            format=OutputFormat.PDF,
            output_path=output_path,
            size_bytes=output_path.stat().st_size,
            publisher=self.name,
            spec=spec,
            publish_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )

    def is_available(self) -> bool:
        try:
            import weasyprint  # noqa: F401

            return True
        except ImportError:
            return False
