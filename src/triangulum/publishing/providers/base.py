from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar

from triangulum.models.document import PublishedDocument, TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec


class PublishProvider(ABC):
    name: ClassVar[str]
    output_format: ClassVar[OutputFormat]

    @abstractmethod
    def render(
        self,
        doc: TranslatedDocument,
        output_path: Path,
        *,
        spec: PublishSpec,
    ) -> PublishedDocument:
        """Render translated document to output_path, return PublishedDocument."""

    def is_available(self) -> bool:
        return True
