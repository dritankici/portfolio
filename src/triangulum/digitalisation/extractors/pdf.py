from __future__ import annotations

from pathlib import Path

import pypdf
from pdfminer.high_level import extract_pages
from pdfminer.layout import LAParams, LTTextBox

from triangulum.models.page import BoundingBox, Page, TextBlock


class PdfExtractor:
    """Extracts text from digital PDFs using pdfminer for layout analysis."""

    def extract_pages(self, path: Path, doc_id: str) -> list[Page]:
        pages: list[Page] = []

        with pypdf.PdfReader(str(path)) as reader:
            page_sizes = [(p.mediabox.width, p.mediabox.height) for p in reader.pages]

        laparams = LAParams(
            line_margin=0.5,
            word_margin=0.1,
            char_margin=2.0,
            boxes_flow=0.5,
        )

        for page_num, layout in enumerate(extract_pages(str(path), laparams=laparams), start=1):
            width_pt = float(layout.width)
            height_pt = float(layout.height)
            blocks: list[TextBlock] = []
            block_idx = 0

            for element in layout:
                if not isinstance(element, LTTextBox):
                    continue
                text = element.get_text().strip()
                if not text:
                    continue

                block_idx += 1
                block_id = f"{doc_id}:p{page_num}:b{block_idx}"

                x0, y0, x1, y1 = element.x0, element.y0, element.x1, element.y1
                bbox = BoundingBox(
                    page=page_num,
                    x0=x0,
                    y0=height_pt - y1,  # flip y-axis (PDF origin is bottom-left)
                    x1=x1,
                    y1=height_pt - y0,
                )
                blocks.append(
                    TextBlock(
                        id=block_id,
                        text=text,
                        confidence=None,  # native text, no OCR confidence
                        bbox=bbox,
                    )
                )

            pages.append(
                Page(
                    number=page_num,
                    blocks=blocks,
                    width_pt=width_pt,
                    height_pt=height_pt,
                )
            )

        return pages
