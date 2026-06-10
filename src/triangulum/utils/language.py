from __future__ import annotations

# Minimal BCP-47 normalisation — maps common aliases to canonical tags
_ALIASES: dict[str, str] = {
    "english": "en",
    "german": "de",
    "french": "fr",
    "spanish": "es",
    "italian": "it",
    "dutch": "nl",
    "portuguese": "pt",
    "polish": "pl",
    "russian": "ru",
    "chinese": "zh",
    "japanese": "ja",
    "arabic": "ar",
    "albanian": "sq",
}


def normalise_language_tag(tag: str) -> str:
    """Lower-case and map common aliases to BCP-47 tags."""
    tag = tag.strip().lower()
    return _ALIASES.get(tag, tag)


def validate_language_pair(source: str, target: str) -> tuple[str, str]:
    """Normalise and validate that source != target."""
    src = normalise_language_tag(source)
    tgt = normalise_language_tag(target)
    if src == tgt and src != "auto":
        raise ValueError(f"Source and target language must differ; got '{src}' for both")
    return src, tgt
