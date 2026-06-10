"""No-op provider for PDFs with native text — skips OCR entirely."""
from __future__ import annotations

from typing import ClassVar

from PIL import Image

from triangulum.digitalisation.providers.base import OcrProvider
from triangulum.models.page import TextBlock


class PassthroughProvider(OcrProvider):
    name: ClassVar[str] = "passthrough"

    def extract(
        self,
        image: Image.Image,
        language: str,
        *,
        dpi: int = 300,
    ) -> list[TextBlock]:
        # Native text is extracted by the PDF extractor directly; this provider is a no-op.
        return []

    def is_available(self) -> bool:
        return True
