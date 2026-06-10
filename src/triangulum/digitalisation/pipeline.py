from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path

import structlog

from triangulum.config.settings import get_settings
from triangulum.digitalisation.extractors.image import ImageExtractor
from triangulum.digitalisation.extractors.pdf import PdfExtractor
from triangulum.digitalisation.ingestor import FileIngestor
from triangulum.digitalisation.providers.base import OcrProvider
from triangulum.digitalisation.providers.tesseract import TesseractProvider
from triangulum.models.document import DigitalisedDocument, RawDocument
from triangulum.models.page import Page

log = structlog.get_logger()


class DigitalisationPipeline:
    def __init__(
        self,
        ocr_provider: OcrProvider | None = None,
        dpi: int | None = None,
    ) -> None:
        settings = get_settings()
        self.dpi = dpi or settings.ocr.dpi
        self.ocr_provider = ocr_provider or self._default_provider(settings)
        self._pdf_extractor = PdfExtractor()
        self._image_extractor = ImageExtractor(self.ocr_provider, dpi=self.dpi)
        self._ingestor = FileIngestor()

    @staticmethod
    def _default_provider(settings: "triangulum.config.settings.TriangulumSettings") -> OcrProvider:  # noqa: F821
        from triangulum.config.settings import TriangulumSettings

        provider = TesseractProvider(
            tesseract_cmd=str(settings.ocr.tesseract_cmd) if settings.ocr.tesseract_cmd else None
        )
        if not provider.is_available():
            log.warning("Tesseract not available; using passthrough provider")
            from triangulum.digitalisation.providers.passthrough import PassthroughProvider

            return PassthroughProvider()
        return provider

    def run(self, path: Path, source_language: str = "auto") -> DigitalisedDocument:
        log.info("digitalisation.start", path=str(path))
        start = time.monotonic()

        raw = self._ingestor.ingest(path, source_language)
        pages = self._extract_pages(raw)

        elapsed = time.monotonic() - start
        log.info("digitalisation.complete", pages=len(pages), duration_s=round(elapsed, 2))

        return DigitalisedDocument(
            id=raw.id,
            raw=raw,
            pages=pages,
            ocr_provider=self.ocr_provider.name if pages else None,
            extraction_duration_s=elapsed,
            created_at=datetime.now(timezone.utc),
        )

    def _extract_pages(self, raw: RawDocument) -> list[Page]:
        lang = raw.source_language.value

        if self._ingestor.is_pdf(raw):
            # Try native text first; fall back to OCR if pages are empty
            pages = self._pdf_extractor.extract_pages(raw.source_path, raw.id)
            has_text = any(p.blocks for p in pages)
            if has_text:
                log.debug("digitalisation.native_pdf", pages=len(pages))
                return pages
            log.debug("digitalisation.scanned_pdf_fallback_to_ocr")
            return self._image_extractor.extract_from_pdf(raw.source_path, raw.id, lang)

        if self._ingestor.is_image(raw):
            return self._image_extractor.extract_from_image_file(raw.source_path, raw.id, lang)

        if self._ingestor.is_office(raw):
            pdf_path = self._convert_office_to_pdf(raw.source_path)
            return self._pdf_extractor.extract_pages(pdf_path, raw.id)

        raise ValueError(f"No extractor for mime type: {raw.mime_type}")

    @staticmethod
    def _convert_office_to_pdf(path: Path) -> Path:
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [
                    "libreoffice",
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    tmp,
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode != 0:
                raise RuntimeError(f"LibreOffice conversion failed: {result.stderr}")
            out = Path(tmp) / (path.stem + ".pdf")
            if not out.exists():
                raise RuntimeError(f"Expected output not found: {out}")
            # Copy to a stable temp location since the temp dir will be deleted
            import shutil

            stable = Path(tempfile.mktemp(suffix=".pdf"))
            shutil.copy2(out, stable)
            return stable
