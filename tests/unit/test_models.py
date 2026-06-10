from __future__ import annotations

from datetime import datetime, timezone

import pytest

from triangulum.models.document import DigitalisedDocument, DocumentId, RawDocument, SourceLanguage
from triangulum.models.page import BoundingBox, Page, TextBlock
from triangulum.models.publishing import OutputFormat, PublishSpec
from triangulum.models.translation import Glossary, GlossaryEntry, TranslationUnit


def test_text_block_frozen():
    block = TextBlock(id="b1", text="hello")
    with pytest.raises(Exception):
        block.text = "world"  # type: ignore[misc]


def test_page_word_count():
    page = Page(
        number=1,
        blocks=[
            TextBlock(id="b1", text="hello world"),
            TextBlock(id="b2", text="foo bar baz"),
        ],
    )
    assert page.word_count == 5


def test_page_text():
    page = Page(
        number=1,
        blocks=[TextBlock(id="b1", text="line one"), TextBlock(id="b2", text="line two")],
    )
    assert "line one" in page.text
    assert "line two" in page.text


def test_digitalised_word_count(sample_digitalised: DigitalisedDocument):
    assert sample_digitalised.word_count == 2


def test_digitalised_page_count(sample_digitalised: DigitalisedDocument):
    assert sample_digitalised.page_count == 1


def test_glossary_lookup_case_insensitive():
    glossary = Glossary(
        source_language="en",
        target_language="de",
        entries=[GlossaryEntry(source_term="Hello", target_term="Hallo", source_language="en", target_language="de")],
    )
    assert glossary.lookup("hello") == "Hallo"
    assert glossary.lookup("HELLO") == "Hallo"
    assert glossary.lookup("goodbye") is None


def test_publish_spec_defaults():
    spec = PublishSpec()
    assert spec.format == OutputFormat.PDF
    assert spec.page_size == "A4"


def test_translation_unit_frozen(sample_translation_unit: TranslationUnit):
    with pytest.raises(Exception):
        sample_translation_unit.translated_text = "changed"  # type: ignore[misc]


def test_document_id_serialisation(sample_digitalised: DigitalisedDocument):
    json_str = sample_digitalised.model_dump_json()
    restored = DigitalisedDocument.model_validate_json(json_str)
    assert restored.id == sample_digitalised.id
    assert restored.page_count == sample_digitalised.page_count
