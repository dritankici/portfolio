from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlmodel import Field, Session, SQLModel, create_engine, select

from triangulum.utils.hashing import text_hash


class TMEntry(SQLModel, table=True):
    __tablename__ = "translation_memory"

    id: Optional[int] = Field(default=None, primary_key=True)
    source_hash: str = Field(index=True)
    source_language: str
    target_language: str
    source_text: str
    translated_text: str
    provider: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TranslationMemory:
    def __init__(self, db_path: Path) -> None:
        db_path = db_path.expanduser()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._engine = create_engine(f"sqlite:///{db_path}")
        SQLModel.metadata.create_all(self._engine)

    def lookup(self, text: str, source_language: str, target_language: str) -> str | None:
        h = text_hash(text)
        with Session(self._engine) as session:
            stmt = select(TMEntry).where(
                TMEntry.source_hash == h,
                TMEntry.source_language == source_language,
                TMEntry.target_language == target_language,
            )
            entry = session.exec(stmt).first()
            return entry.translated_text if entry else None

    def store(
        self,
        source_text: str,
        translated_text: str,
        source_language: str,
        target_language: str,
        provider: str,
    ) -> None:
        h = text_hash(source_text)
        with Session(self._engine) as session:
            # Upsert: delete existing entry if it exists
            stmt = select(TMEntry).where(
                TMEntry.source_hash == h,
                TMEntry.source_language == source_language,
                TMEntry.target_language == target_language,
            )
            existing = session.exec(stmt).first()
            if existing:
                session.delete(existing)
            session.add(
                TMEntry(
                    source_hash=h,
                    source_language=source_language,
                    target_language=target_language,
                    source_text=source_text,
                    translated_text=translated_text,
                    provider=provider,
                )
            )
            session.commit()

    def stats(self) -> dict[str, int]:
        with Session(self._engine) as session:
            total = len(session.exec(select(TMEntry)).all())
        return {"total_entries": total}
