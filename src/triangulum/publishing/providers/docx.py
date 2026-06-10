from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import ClassVar

from triangulum.models.document import PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.publishing.providers.base import PublishProvider


class DocxPublisher(PublishProvider):
    name: ClassVar[str] = "python-docx"
    output_format: ClassVar[OutputFormat] = OutputFormat.DOCX

    def render(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec,
    ) -> PublishedDocument:
        from docx import Document
        from docx.shared import Pt

        start = time.monotonic()
        title = spec.title or doc.digitalised.raw.metadata.get("title", "Document")

        word_doc = Document()
        word_doc.add_heading(title, level=0)

        for page in doc.digitalised.pages:
            translated_units = doc.get_translated_page(page.number)
            unit_map = {u.block_id: u.translated_text for u in translated_units}

            for block in page.blocks:
                text = unit_map.get(block.id, block.text)
                if not text:
                    continue
                if block.block_type == "heading":
                    word_doc.add_heading(text, level=2)
                elif block.block_type == "list_item":
                    word_doc.add_paragraph(text, style="List Bullet")
                else:
                    para = word_doc.add_paragraph(text)
                    para.style.font.size = Pt(spec.font_size_pt)

        word_doc.save(str(output_path))

        elapsed = time.monotonic() - start
        return PublishedDocument(
            id=doc.id,
            translated=doc,
            format=OutputFormat.DOCX,
            output_path=output_path,
            size_bytes=output_path.stat().st_size,
            publisher=self.name,
            spec=spec,
            publish_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )

    def is_available(self) -> bool:
        try:
            import docx  # noqa: F401

            return True
        except ImportError:
            return False
