from __future__ import annotations

import tomllib
from pathlib import Path


class GlossaryManager:
    def __init__(self, glossary_dir: Path) -> None:
        self._dir = glossary_dir.expanduser()

    def _path(self, source_language: str, target_language: str) -> Path:
        self._dir.mkdir(parents=True, exist_ok=True)
        return self._dir / f"{source_language}-{target_language}.toml"

    def load(self, source_language: str, target_language: str) -> dict[str, str]:
        path = self._path(source_language, target_language)
        if not path.exists():
            return {}
        with open(path, "rb") as f:
            data = tomllib.load(f)
        return data.get("terms", {})

    def add(self, source_term: str, target_term: str, source_language: str, target_language: str) -> None:
        terms = self.load(source_language, target_language)
        terms[source_term] = target_term
        self._save(terms, source_language, target_language)

    def _save(self, terms: dict[str, str], source_language: str, target_language: str) -> None:
        path = self._path(source_language, target_language)
        lines = ["[terms]"] + [f'{k} = "{v}"' for k, v in sorted(terms.items())]
        path.write_text("\n".join(lines) + "\n")
