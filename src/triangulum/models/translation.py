from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TranslationUnit(BaseModel):
    model_config = ConfigDict(frozen=True)

    block_id: str
    source_text: str
    translated_text: str
    source_language: str
    target_language: str
    provider: str
    from_memory: bool = False
    confidence: float | None = None
    glossary_terms_applied: list[str] = []


class TranslationMemoryEntry(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_hash: str
    source_language: str
    target_language: str
    source_text: str
    translated_text: str
    provider: str
    created_at: datetime


class GlossaryEntry(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_term: str
    target_term: str
    source_language: str
    target_language: str
    case_sensitive: bool = False


class Glossary(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_language: str
    target_language: str
    entries: list[GlossaryEntry] = []

    def lookup(self, term: str) -> str | None:
        for entry in self.entries:
            if entry.case_sensitive:
                if entry.source_term == term:
                    return entry.target_term
            else:
                if entry.source_term.lower() == term.lower():
                    return entry.target_term
        return None
