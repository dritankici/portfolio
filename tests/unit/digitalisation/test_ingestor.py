from __future__ import annotations

from pathlib import Path

import pytest

from triangulum.digitalisation.ingestor import FileIngestor


def test_ingest_pdf(tmp_path: Path):
    pdf = tmp_path / "test.pdf"
    # Minimal valid-looking PDF header
    pdf.write_bytes(b"%PDF-1.4\n%%EOF")
    ingestor = FileIngestor()
    raw = ingestor.ingest(pdf, "en")
    assert raw.mime_type == "application/pdf"
    assert raw.source_language.value == "en"
    assert raw.size_bytes > 0
    assert len(raw.id) == 64  # sha256 hex


def test_ingest_missing_file():
    ingestor = FileIngestor()
    with pytest.raises(FileNotFoundError):
        ingestor.ingest(Path("/nonexistent/file.pdf"))


def test_ingest_unsupported_type(tmp_path: Path):
    f = tmp_path / "test.xyz"
    f.write_text("data")
    ingestor = FileIngestor()
    with pytest.raises(ValueError, match="Unsupported file type"):
        ingestor.ingest(f)


def test_is_pdf(tmp_path: Path):
    pdf = tmp_path / "test.pdf"
    pdf.write_bytes(b"%PDF-1.4")
    ingestor = FileIngestor()
    raw = ingestor.ingest(pdf)
    assert ingestor.is_pdf(raw)
    assert not ingestor.is_image(raw)
