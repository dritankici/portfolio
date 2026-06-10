from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from PIL import Image

from triangulum.models.page import TextBlock


class OcrProvider(ABC):
    name: ClassVar[str]
    version: ClassVar[str] = "unknown"
    supported_languages: ClassVar[frozenset[str]] = frozenset()

    @abstractmethod
    def extract(
        self,
        image: Image.Image,
        language: str,
        *,
        dpi: int = 300,
    ) -> list[TextBlock]:
        """Extract text blocks from a PIL image."""

    def is_available(self) -> bool:
        return True
