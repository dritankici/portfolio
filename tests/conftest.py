from __future__ import annotations

import io
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from PIL import Image

from triangulum.models.document import (
    DigitalisedDocument,
    DocumentId,
    RawDocument,
    SourceLanguage,
)
from triangulum.models.page import BoundingBox, Page, TextBlock
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.models.translation import TranslationUnit


@pytest.fixture()
def sample_raw_doc(tmp_path: Path) -> RawDocument:
    p = tmp_path / "sample.pdf"
    p.write_bytes(b"%PDF-1.4 fake")
    from triangulum.digitalisation.ingestor import FileIngestor

    # Patch mime detection
    import mimetypes

    mimetypes.add_type("application/pdf", ".pdf")
    from triangulum.utils.hashing import file_hash

    return RawDocument(
        id=DocumentId(file_hash(p)),
        source_path=p,
        mime_type="application/pdf",
        size_bytes=p.stat().st_size,
        source_language=SourceLanguage.EN,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture()
def sample_text_block() -> TextBlock:
    return TextBlock(
        id="doc1:p1:b1",
        text="Hello world",
        confidence=0.95,
        bbox=BoundingBox(page=1, x0=0, y0=0, x1=100, y1=20),
    )


@pytest.fixture()
def sample_page(sample_text_block: TextBlock) -> Page:
    return Page(number=1, blocks=[sample_text_block], width_pt=595.0, height_pt=842.0)


@pytest.fixture()
def sample_digitalised(sample_raw_doc: RawDocument, sample_page: Page) -> DigitalisedDocument:
    return DigitalisedDocument(
        id=sample_raw_doc.id,
        raw=sample_raw_doc,
        pages=[sample_page],
        ocr_provider=None,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture()
def sample_translation_unit() -> TranslationUnit:
    return TranslationUnit(
        block_id="doc1:p1:b1",
        source_text="Hello world",
        translated_text="Hallo Welt",
        source_language="en",
        target_language="de",
        provider="test",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "requires_tesseract: skip if tesseract binary not found")
    config.addinivalue_line("markers", "requires_network: skip in CI without network")
    config.addinivalue_line("markers", "slow: marks tests as slow")
