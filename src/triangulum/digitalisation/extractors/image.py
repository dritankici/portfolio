from __future__ import annotations

from pathlib import Path

from PIL import Image

from triangulum.digitalisation.providers.base import OcrProvider
from triangulum.models.page import Page


class ImageExtractor:
    """Extracts text from image files (or rasterised PDF pages) via OCR."""

    def __init__(self, provider: OcrProvider, dpi: int = 300) -> None:
        self.provider = provider
        self.dpi = dpi

    def extract_from_image(self, image: Image.Image, page_number: int, doc_id: str, language: str) -> Page:
        blocks = self.provider.extract(image, language, dpi=self.dpi)

        # Re-ID blocks with doc-scoped identifiers
        from triangulum.models.page import TextBlock

        reids: list[TextBlock] = []
        for i, block in enumerate(blocks, start=1):
            reids.append(block.model_copy(update={"id": f"{doc_id}:p{page_number}:b{i}"}))

        width, height = float(image.width), float(image.height)
        return Page(number=page_number, blocks=reids, width_pt=width, height_pt=height)

    def extract_from_pdf(self, path: Path, doc_id: str, language: str) -> list[Page]:
        from pdf2image import convert_from_path

        images = convert_from_path(str(path), dpi=self.dpi)
        return [
            self.extract_from_image(img, page_num, doc_id, language)
            for page_num, img in enumerate(images, start=1)
        ]

    def extract_from_image_file(self, path: Path, doc_id: str, language: str) -> list[Page]:
        img = Image.open(path)
        return [self.extract_from_image(img, 1, doc_id, language)]
