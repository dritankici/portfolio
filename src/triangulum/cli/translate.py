from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.progress import Progress, SpinnerColumn, TextColumn

from triangulum.utils.console import console

app = typer.Typer(help="Translate a digitalised document.")


@app.command("file")
def translate_file(
    path: Path = typer.Argument(..., help="Path to .digitalised.json file."),
    target_language: str = typer.Option(..., "--target-language", "-t", help="Target language (BCP-47)."),
    source_language: str = typer.Option(None, "--source-language", "-s", help="Source language (auto-detected if omitted)."),
    provider: str = typer.Option(None, "--provider", help="Translation provider to use."),
    no_memory: bool = typer.Option(False, "--no-memory", help="Skip translation memory lookup."),
    no_glossary: bool = typer.Option(False, "--no-glossary", help="Skip glossary application."),
    output: Path = typer.Option(None, "--output", "-o", help="Output path for .json result."),
) -> None:
    """Translate a digitalised document."""
    from triangulum.models.document import DigitalisedDocument
    from triangulum.translation.pipeline import TranslationPipeline

    if output is None:
        output = path.with_suffix("").with_suffix(f".{target_language}.translated.json")

    doc = DigitalisedDocument.model_validate_json(path.read_text())

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task(f"Translating {doc.page_count} pages to {target_language}…")
        pipeline = TranslationPipeline(
            use_memory=not no_memory,
            use_glossary=not no_glossary,
        )
        result = pipeline.run(doc, target_language, source_language=source_language, preferred_provider=provider)

    output.write_text(result.model_dump_json(indent=2))
    console.print(
        f"[green]✓[/green] {len(result.units)} units, TM hit rate {result.tm_hit_rate:.0%} "
        f"via {result.translation_provider} → {output}"
    )


@app.command("batch")
def translate_batch(
    glob_pattern: str = typer.Argument(...),
    target_language: str = typer.Option(..., "--target-language", "-t"),
    provider: str = typer.Option(None, "--provider"),
    output_dir: Path = typer.Option(Path("."), "--output-dir"),
) -> None:
    """Translate multiple digitalised documents."""
    import glob as glob_module

    from triangulum.models.document import DigitalisedDocument
    from triangulum.translation.pipeline import TranslationPipeline

    paths = [Path(p) for p in glob_module.glob(glob_pattern)]
    if not paths:
        console.print(f"[yellow]No files matched: {glob_pattern}[/yellow]")
        raise typer.Exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    pipeline = TranslationPipeline()

    for path in paths:
        doc = DigitalisedDocument.model_validate_json(path.read_text())
        out = output_dir / path.with_suffix("").with_suffix(f".{target_language}.translated.json").name
        result = pipeline.run(doc, target_language, preferred_provider=provider)
        out.write_text(result.model_dump_json(indent=2))
        console.print(f"[green]✓[/green] {path.name} → {out}")
