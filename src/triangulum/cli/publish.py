from __future__ import annotations

from pathlib import Path
from typing import List

import typer
from rich.progress import Progress, SpinnerColumn, TextColumn

from triangulum.utils.console import console

app = typer.Typer(help="Publish a translated document to various formats.")


@app.command("file")
def publish_file(
    path: Path = typer.Argument(..., help="Path to .translated.json file."),
    format: List[str] = typer.Option(["pdf"], "--format", "-f", help="Output format(s): pdf, epub, docx, html."),
    output: Path = typer.Option(None, "--output", "-o", help="Output path prefix (extension added automatically)."),
    page_size: str = typer.Option("A4", "--page-size"),
    font_family: str = typer.Option("sans-serif", "--font-family"),
    title: str = typer.Option(None, "--title"),
    author: str = typer.Option(None, "--author"),
) -> None:
    """Publish a translated document."""
    from triangulum.models.document import TranslatedDocument
    from triangulum.models.publishing import OutputFormat, PublishSpec
    from triangulum.publishing.pipeline import PublishingPipeline

    doc = TranslatedDocument.model_validate_json(path.read_text())
    pipeline = PublishingPipeline()
    base = output or path.with_suffix("")

    for fmt_str in format:
        try:
            fmt = OutputFormat(fmt_str.lower())
        except ValueError:
            console.print(f"[red]Unknown format: {fmt_str}[/red]")
            continue

        out_path = base.with_suffix(f".{fmt.value}")
        spec = PublishSpec(
            format=fmt,
            page_size=page_size,  # type: ignore[arg-type]
            font_family=font_family,
            title=title,
            author=author,
        )

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(f"Rendering {fmt.value.upper()}…")
            result = pipeline.run(doc, out_path, spec=spec)

        size_kb = result.size_bytes // 1024
        console.print(f"[green]✓[/green] {fmt.value.upper()} ({size_kb} KB) → {out_path}")


@app.command("batch")
def publish_batch(
    glob_pattern: str = typer.Argument(...),
    format: List[str] = typer.Option(["pdf"], "--format", "-f"),
    output_dir: Path = typer.Option(Path("."), "--output-dir"),
) -> None:
    """Publish multiple translated documents."""
    import glob as glob_module

    from triangulum.models.document import TranslatedDocument
    from triangulum.models.publishing import OutputFormat, PublishSpec
    from triangulum.publishing.pipeline import PublishingPipeline

    paths = [Path(p) for p in glob_module.glob(glob_pattern)]
    if not paths:
        console.print(f"[yellow]No files matched: {glob_pattern}[/yellow]")
        raise typer.Exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    pipeline = PublishingPipeline()

    for path in paths:
        doc = TranslatedDocument.model_validate_json(path.read_text())
        for fmt_str in format:
            fmt = OutputFormat(fmt_str.lower())
            out = output_dir / path.with_suffix(f".{fmt.value}").name
            spec = PublishSpec(format=fmt)
            result = pipeline.run(doc, out, spec=spec)
            console.print(f"[green]✓[/green] {path.name} → {out}")
