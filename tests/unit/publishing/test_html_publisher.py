from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from triangulum.models.document import TranslatedDocument
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.models.translation import TranslationUnit
from triangulum.publishing.providers.html import HtmlPublisher


def test_html_publish(tmp_path: Path, sample_digitalised):
    unit = TranslationUnit(
        block_id="doc1:p1:b1",
        source_text="Hello world",
        translated_text="Hallo Welt",
        source_language="en",
        target_language="de",
        provider="test",
    )
    translated = TranslatedDocument(
        id=sample_digitalised.id,
        digitalised=sample_digitalised,
        target_language="de",
        units=[unit],
        translation_provider="test",
        created_at=datetime.now(timezone.utc),
    )

    publisher = HtmlPublisher()
    spec = PublishSpec(format=OutputFormat.HTML, title="Test Doc")
    out = tmp_path / "output.html"
    result = publisher.render(translated, out, spec=spec)

    assert out.exists()
    content = out.read_text()
    assert "Hallo Welt" in content
    assert result.size_bytes > 0
    assert result.format == OutputFormat.HTML


def test_html_publish_contains_title(tmp_path: Path, sample_digitalised):
    translated = TranslatedDocument(
        id=sample_digitalised.id,
        digitalised=sample_digitalised,
        target_language="de",
        units=[],
        translation_provider="test",
        created_at=datetime.now(timezone.utc),
    )
    publisher = HtmlPublisher()
    spec = PublishSpec(format=OutputFormat.HTML, title="My Special Title")
    out = tmp_path / "output.html"
    publisher.render(translated, out, spec=spec)
    assert "My Special Title" in out.read_text()
