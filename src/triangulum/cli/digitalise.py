from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.progress import Progress, SpinnerColumn, TextColumn

from triangulum.utils.console import console

app = typer.Typer(help="Digitalise documents (ingest + OCR).")


@app.command("file")
def digitalise_file(
    path: Path = typer.Argument(..., help="Path to the document to digitalise."),
    language: str = typer.Option("auto", "--language", "-l", help="Source language (BCP-47 or 'auto')."),
    ocr_provider: str = typer.Option("tesseract", "--ocr-provider", help="OCR provider to use."),
    dpi: int = typer.Option(300, "--dpi", help="DPI for rasterisation."),
    output: Path = typer.Option(None, "--output", "-o", help="Output path for .json result."),
) -> None:
    """Ingest and OCR a single document."""
    from triangulum.digitalisation.pipeline import DigitalisationPipeline

    if output is None:
        output = path.with_suffix(".digitalised.json")

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task(f"Digitalising {path.name}…")
        pipeline = DigitalisationPipeline(dpi=dpi)
        result = pipeline.run(path, source_language=language)

    output.write_text(result.model_dump_json(indent=2))
    console.print(f"[green]✓[/green] {result.page_count} pages, {result.word_count} words → {output}")


@app.command("batch")
def digitalise_batch(
    glob_pattern: str = typer.Argument(..., help="Glob pattern matching documents (e.g. 'docs/*.pdf')."),
    language: str = typer.Option("auto", "--language", "-l"),
    dpi: int = typer.Option(300, "--dpi"),
    output_dir: Path = typer.Option(Path("."), "--output-dir"),
    concurrency: int = typer.Option(4, "--concurrency"),
) -> None:
    """Digitalise multiple documents matching a glob pattern."""
    import glob as glob_module

    paths = [Path(p) for p in glob_module.glob(glob_pattern)]
    if not paths:
        console.print(f"[yellow]No files matched: {glob_pattern}[/yellow]")
        raise typer.Exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    from triangulum.digitalisation.pipeline import DigitalisationPipeline

    pipeline = DigitalisationPipeline(dpi=dpi)
    for path in paths:
        out = output_dir / path.with_suffix(".digitalised.json").name
        result = pipeline.run(path, source_language=language)
        out.write_text(result.model_dump_json(indent=2))
        console.print(f"[green]✓[/green] {path.name} → {out}")
