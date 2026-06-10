from __future__ import annotations

import functools
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from triangulum.models.publishing import OutputFormat


class OcrSettings(BaseModel):
    provider: Literal["tesseract", "easyocr"] = "tesseract"
    tesseract_cmd: Path | None = None
    dpi: int = 300
    language: str = "auto"


class TranslationSettings(BaseModel):
    default_provider: str = "deepl"
    fallback_provider: str | None = "llm"
    use_memory: bool = True
    use_glossary: bool = True
    memory_db_path: Path = Path("~/.triangulum/tm.db")
    glossary_dir: Path = Path("~/.triangulum/glossaries")


class PublishingSettings(BaseModel):
    default_format: OutputFormat = OutputFormat.PDF
    page_size: Literal["A4", "A5", "Letter"] = "A4"
    font_family: str = "sans-serif"
    css_override_path: Path | None = None
    templates_dir: Path | None = None


class DeepLSettings(BaseModel):
    api_key: SecretStr = SecretStr("")
    free_tier: bool = False
    glossary_id: str | None = None

    def has_key(self) -> bool:
        return bool(self.api_key.get_secret_value())


class LibreTranslateSettings(BaseModel):
    url: str = "http://localhost:5000"
    api_key: SecretStr | None = None


class LlmSettings(BaseModel):
    model: str = "gpt-4o-mini"
    api_key: SecretStr | None = None
    temperature: float = 0.1
    max_tokens: int = 4000
    system_prompt: str | None = None


class TriangulumSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TRIANGULUM_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    ocr: OcrSettings = OcrSettings()
    translation: TranslationSettings = TranslationSettings()
    publishing: PublishingSettings = PublishingSettings()
    deepl: DeepLSettings = DeepLSettings()
    libretranslate: LibreTranslateSettings = LibreTranslateSettings()
    llm: LlmSettings = LlmSettings()
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_format: Literal["pretty", "json"] = "pretty"
    data_dir: Path = Path("~/.triangulum")


@functools.lru_cache(maxsize=1)
def get_settings() -> TriangulumSettings:
    return TriangulumSettings()
