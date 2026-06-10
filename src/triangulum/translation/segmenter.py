from __future__ import annotations

import re


class TextSegmenter:
    """Split text into segments suitable for translation."""

    _SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

    def segment(self, text: str, mode: str = "paragraph") -> list[str]:
        if mode == "paragraph":
            return [p.strip() for p in text.split("\n\n") if p.strip()]
        if mode == "sentence":
            return [s.strip() for s in self._SENTENCE_END.split(text) if s.strip()]
        return [text] if text.strip() else []
