from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

import typer
from rich.table import Table

from triangulum.utils.console import console

app = typer.Typer(help="Run the full digitalise → translate → publish pipeline.")


@app.callback(invoke_without_command=True)
def run(
    path: Path = typer.Argument(..., help="Source document to process."),
    target_language: str = typer.Option(..., "--target-language", "-t", help="Target language (BCP-47)."),
    source_language: str = typer.Option("auto", "--source-language", "-s"),
    format: List[str] = typer.Option(["pdf"], "--format", "-f"),
    provider: str = typer.Option(None, "--provider", help="Translation provider."),
    output_dir: Path = typer.Option(None, "--output-dir", "-o"),
    dpi: int = typer.Option(300, "--dpi"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show plan without executing."),
    checkpoint: bool = typer.Option(False, "--checkpoint", help="Save intermediate .json files."),
) -> None:
    """Full pipeline: digitalise → translate → publish a document."""
    from triangulum.digitalisation.pipeline import DigitalisationPipeline
    from triangulum.models.publishing import OutputFormat, PublishSpec
    from triangulum.publishing.pipeline import PublishingPipeline
    from triangulum.translation.pipeline import TranslationPipeline

    if not path.exists():
        console.print(f"[red]File not found: {path}[/red]")
        raise typer.Exit(1)

    out_dir = output_dir or path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    if dry_run:
        table = Table(title="Triangulum — Dry Run Plan")
        table.add_column("Step")
        table.add_column("Detail")
        table.add_row("Input", str(path))
        table.add_row("Source language", source_language)
        table.add_row("Target language", target_language)
        table.add_row("Output format(s)", ", ".join(format))
        table.add_row("Output directory", str(out_dir))
        table.add_row("OCR DPI", str(dpi))
        table.add_row("Translation provider", provider or "auto")
        console.print(table)
        return

    # Stage 1: Digitalise
    console.rule("[bold]Stage 1: Digitalisation[/bold]")
    d_pipeline = DigitalisationPipeline(dpi=dpi)
    digitalised = d_pipeline.run(path, source_language=source_language)
    console.print(f"[green]✓[/green] {digitalised.page_count} pages, {digitalised.word_count} words")

    if checkpoint:
        cp = out_dir / path.with_suffix(".digitalised.json").name
        cp.write_text(digitalised.model_dump_json(indent=2))
        console.print(f"  checkpoint → {cp}")

    # Stage 2: Translate
    console.rule("[bold]Stage 2: Translation[/bold]")
    t_pipeline = TranslationPipeline()
    translated = t_pipeline.run(
        digitalised, target_language, source_language=source_language, preferred_provider=provider
    )
    console.print(
        f"[green]✓[/green] {len(translated.units)} units via {translated.translation_provider} "
        f"(TM hit rate: {translated.tm_hit_rate:.0%})"
    )

    if checkpoint:
        cp = out_dir / path.with_suffix(f".{target_language}.translated.json").name
        cp.write_text(translated.model_dump_json(indent=2))
        console.print(f"  checkpoint → {cp}")

    # Stage 3: Publish
    console.rule("[bold]Stage 3: Publishing[/bold]")
    p_pipeline = PublishingPipeline()
    for fmt_str in format:
        fmt = OutputFormat(fmt_str.lower())
        out_path = out_dir / path.with_suffix(f".{target_language}.{fmt.value}").name
        spec = PublishSpec(format=fmt)
        published = p_pipeline.run(translated, out_path, spec=spec)
        size_kb = published.size_bytes // 1024
        console.print(f"[green]✓[/green] {fmt.value.upper()} ({size_kb} KB) → {out_path}")

    console.rule("[bold green]Done[/bold green]")
