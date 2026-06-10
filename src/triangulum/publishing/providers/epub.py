from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import ClassVar

from triangulum.models.document import PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.publishing.providers.base import PublishProvider
from triangulum.publishing.renderer import render_html


class EpubPublisher(PublishProvider):
    name: ClassVar[str] = "ebooklib"
    output_format: ClassVar[OutputFormat] = OutputFormat.EPUB

    def render(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec,
    ) -> PublishedDocument:
        from ebooklib import epub

        start = time.monotonic()
        title = spec.title or doc.digitalised.raw.metadata.get("title", "Document")
        author = spec.author or doc.digitalised.raw.metadata.get("author", "")

        book = epub.EpubBook()
        book.set_title(title)
        book.set_language(spec.language)
        if author:
            book.add_author(author)

        chapters: list[epub.EpubHtml] = []

        for page in doc.digitalised.pages:
            translated_units = doc.get_translated_page(page.number)
            unit_map = {u.block_id: u.translated_text for u in translated_units}

            blocks_html = []
            for block in page.blocks:
                text = unit_map.get(block.id, block.text)
                if block.block_type == "heading":
                    blocks_html.append(f"<h2>{text}</h2>")
                elif block.block_type == "list_item":
                    blocks_html.append(f"<li>{text}</li>")
                else:
                    blocks_html.append(f"<p>{text}</p>")

            chapter = epub.EpubHtml(
                title=f"Page {page.number}",
                file_name=f"page_{page.number:04d}.xhtml",
                lang=spec.language,
            )
            chapter.content = f"<html><body>{''.join(blocks_html)}</body></html>"
            book.add_item(chapter)
            chapters.append(chapter)

        book.toc = tuple(chapters)
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        book.spine = ["nav"] + chapters

        epub.write_epub(str(output_path), book, {})

        elapsed = time.monotonic() - start
        return PublishedDocument(
            id=doc.id,
            translated=doc,
            format=OutputFormat.EPUB,
            output_path=output_path,
            size_bytes=output_path.stat().st_size,
            publisher=self.name,
            spec=spec,
            publish_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )

    def is_available(self) -> bool:
        try:
            import ebooklib  # noqa: F401

            return True
        except ImportError:
            return False
