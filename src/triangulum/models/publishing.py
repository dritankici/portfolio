from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict


class OutputFormat(str, Enum):
    PDF = "pdf"
    EPUB = "epub"
    DOCX = "docx"
    HTML = "html"


class PublishSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    format: OutputFormat = OutputFormat.PDF
    page_size: Literal["A4", "A5", "Letter"] = "A4"
    font_family: str = "sans-serif"
    font_size_pt: float = 11.0
    css_override_path: Path | None = None
    template_path: Path | None = None
    cover_image_path: Path | None = None
    include_toc: bool = True
    toc_depth: int = 3
    include_page_numbers: bool = True
    title: str | None = None
    author: str | None = None
    language: str = "en"
