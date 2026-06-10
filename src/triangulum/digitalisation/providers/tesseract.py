from __future__ import annotations

import importlib.util
from typing import ClassVar

from PIL import Image

from triangulum.digitalisation.providers.base import OcrProvider
from triangulum.models.page import BoundingBox, TextBlock


class TesseractProvider(OcrProvider):
    name: ClassVar[str] = "tesseract"

    def __init__(self, tesseract_cmd: str | None = None) -> None:
        if tesseract_cmd:
            import pytesseract

            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def is_available(self) -> bool:
        if importlib.util.find_spec("pytesseract") is None:
            return False
        try:
            import pytesseract

            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False

    def extract(
        self,
        image: Image.Image,
        language: str,
        *,
        dpi: int = 300,
    ) -> list[TextBlock]:
        import pytesseract

        lang = "eng" if language in ("en", "auto") else language

        data = pytesseract.image_to_data(
            image,
            lang=lang,
            output_type=pytesseract.Output.DICT,
        )

        blocks: list[TextBlock] = []
        n = len(data["text"])
        for i in range(n):
            text = data["text"][i].strip()
            if not text:
                continue
            conf = float(data["conf"][i])
            if conf < 0:
                continue

            block_num = data["block_num"][i]
            page_num = data["page_num"][i]
            left, top, width, height = (
                data["left"][i],
                data["top"][i],
                data["width"][i],
                data["height"][i],
            )
            bbox = BoundingBox(
                page=page_num,
                x0=float(left),
                y0=float(top),
                x1=float(left + width),
                y1=float(top + height),
            )
            block_id = f"tess:p{page_num}:b{block_num}:w{i}"
            blocks.append(
                TextBlock(
                    id=block_id,
                    text=text,
                    confidence=conf / 100.0,
                    bbox=bbox,
                )
            )

        return blocks
