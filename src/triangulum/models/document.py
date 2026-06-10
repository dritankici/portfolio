from __future__ import annotations

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import NewType

from pydantic import BaseModel, ConfigDict, computed_field

from triangulum.models.page import Page
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.models.translation import TranslationUnit

DocumentId = NewType("DocumentId", str)


class SourceLanguage(str, Enum):
    AUTO = "auto"
    EN = "en"
    DE = "de"
    FR = "fr"
    ES = "es"
    IT = "it"
    NL = "nl"
    PT = "pt"
    PL = "pl"
    RU = "ru"
    ZH = "zh"
    JA = "ja"
    AR = "ar"
    SQ = "sq"  # Albanian — relevant for Triangulum's regional focus


class RawDocument(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: DocumentId
    source_path: Path
    mime_type: str
    size_bytes: int
    source_language: SourceLanguage = SourceLanguage.AUTO
    metadata: dict[str, str] = {}
    created_at: datetime


class DigitalisedDocument(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: DocumentId
    raw: RawDocument
    pages: list[Page]
    ocr_provider: str | None = None
    extraction_duration_s: float = 0.0
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def word_count(self) -> int:
        return sum(p.word_count for p in self.pages)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def page_count(self) -> int:
        return len(self.pages)

    def get_all_blocks_flat(self) -> list[tuple[int, "triangulum.models.page.TextBlock"]]:  # noqa: F821
        from triangulum.models.page import TextBlock  # local to avoid circular at module level

        result: list[tuple[int, TextBlock]] = []
        for page in self.pages:
            for block in page.blocks:
                result.append((page.number, block))
        return result


class TranslatedDocument(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: DocumentId
    digitalised: DigitalisedDocument
    target_language: str
    units: list[TranslationUnit]
    translation_provider: str
    translation_duration_s: float = 0.0
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def tm_hit_rate(self) -> float:
        if not self.units:
            return 0.0
        hits = sum(1 for u in self.units if u.from_memory)
        return hits / len(self.units)

    def get_translated_page(self, page_number: int) -> list[TranslationUnit]:
        page = next((p for p in self.digitalised.pages if p.number == page_number), None)
        if page is None:
            return []
        block_ids = {b.id for b in page.blocks}
        return [u for u in self.units if u.block_id in block_ids]


class PublishedDocument(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: DocumentId
    translated: TranslatedDocument
    format: OutputFormat
    output_path: Path
    size_bytes: int
    publisher: str
    spec: PublishSpec
    publish_duration_s: float = 0.0
    created_at: datetime
