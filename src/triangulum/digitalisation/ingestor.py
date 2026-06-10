from __future__ import annotations

import mimetypes
from datetime import datetime, timezone
from pathlib import Path

from triangulum.models.document import DocumentId, RawDocument, SourceLanguage
from triangulum.utils.hashing import file_hash

_SUPPORTED_MIMES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/tiff",
    "image/webp",
    "image/bmp",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
}


class FileIngestor:
    def ingest(self, path: Path, source_language: str = "auto") -> RawDocument:
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type is None:
            mime_type = "application/octet-stream"

        if mime_type not in _SUPPORTED_MIMES:
            raise ValueError(
                f"Unsupported file type '{mime_type}'. Supported: {sorted(_SUPPORTED_MIMES)}"
            )

        doc_id = DocumentId(file_hash(path))
        size = path.stat().st_size

        try:
            lang = SourceLanguage(source_language)
        except ValueError:
            lang = SourceLanguage.AUTO

        return RawDocument(
            id=doc_id,
            source_path=path.resolve(),
            mime_type=mime_type,
            size_bytes=size,
            source_language=lang,
            metadata={},
            created_at=datetime.now(timezone.utc),
        )

    def is_image(self, raw: RawDocument) -> bool:
        return raw.mime_type.startswith("image/")

    def is_pdf(self, raw: RawDocument) -> bool:
        return raw.mime_type == "application/pdf"

    def is_office(self, raw: RawDocument) -> bool:
        return "word" in raw.mime_type or "document" in raw.mime_type
