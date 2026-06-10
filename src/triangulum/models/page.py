from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict


class BoundingBox(BaseModel):
    model_config = ConfigDict(frozen=True)

    page: int
    x0: float
    y0: float
    x1: float
    y1: float


BlockType = Literal[
    "paragraph",
    "heading",
    "list_item",
    "table_cell",
    "caption",
    "header",
    "footer",
    "unknown",
]


class TextBlock(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    text: str
    confidence: float | None = None
    bbox: BoundingBox | None = None
    block_type: BlockType = "paragraph"
    language: str | None = None


class Page(BaseModel):
    model_config = ConfigDict(frozen=True)

    number: int
    blocks: list[TextBlock]
    width_pt: float = 0.0
    height_pt: float = 0.0
    image_path: Path | None = None

    @property
    def text(self) -> str:
        return "\n".join(b.text for b in self.blocks)

    @property
    def word_count(self) -> int:
        return sum(len(b.text.split()) for b in self.blocks)
