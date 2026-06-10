from __future__ import annotations

from pathlib import Path

import pytest

from triangulum.translation.memory import TranslationMemory


def test_store_and_lookup(tmp_path: Path):
    tm = TranslationMemory(tmp_path / "tm.db")
    tm.store("Hello world", "Hallo Welt", "en", "de", "test")
    result = tm.lookup("Hello world", "en", "de")
    assert result == "Hallo Welt"


def test_lookup_miss(tmp_path: Path):
    tm = TranslationMemory(tmp_path / "tm.db")
    result = tm.lookup("Unknown text", "en", "de")
    assert result is None


def test_upsert_overwrites(tmp_path: Path):
    tm = TranslationMemory(tmp_path / "tm.db")
    tm.store("Hello", "Hallo", "en", "de", "deepl")
    tm.store("Hello", "Grüezi", "en", "de", "llm")
    result = tm.lookup("Hello", "en", "de")
    assert result == "Grüezi"


def test_stats(tmp_path: Path):
    tm = TranslationMemory(tmp_path / "tm.db")
    tm.store("A", "B", "en", "de", "test")
    tm.store("C", "D", "en", "fr", "test")
    stats = tm.stats()
    assert stats["total_entries"] == 2


def test_language_pair_isolation(tmp_path: Path):
    tm = TranslationMemory(tmp_path / "tm.db")
    tm.store("Hello", "Hallo", "en", "de", "test")
    # Same source, different target language — should not match
    result = tm.lookup("Hello", "en", "fr")
    assert result is None
