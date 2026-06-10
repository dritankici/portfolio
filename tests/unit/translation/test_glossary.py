from __future__ import annotations

from pathlib import Path

from triangulum.translation.glossary import GlossaryManager


def test_add_and_load(tmp_path: Path):
    mgr = GlossaryManager(tmp_path)
    mgr.add("Digitalisation", "Digitalisierung", "en", "de")
    terms = mgr.load("en", "de")
    assert terms["Digitalisation"] == "Digitalisierung"


def test_load_empty(tmp_path: Path):
    mgr = GlossaryManager(tmp_path)
    terms = mgr.load("en", "fr")
    assert terms == {}


def test_multiple_terms(tmp_path: Path):
    mgr = GlossaryManager(tmp_path)
    mgr.add("Translation", "Übersetzung", "en", "de")
    mgr.add("Publishing", "Verlag", "en", "de")
    terms = mgr.load("en", "de")
    assert len(terms) == 2
    assert terms["Translation"] == "Übersetzung"
    assert terms["Publishing"] == "Verlag"
