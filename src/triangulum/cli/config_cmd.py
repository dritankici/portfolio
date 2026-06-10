from __future__ import annotations

import json

import typer

from triangulum.utils.console import console

app = typer.Typer(help="Manage Triangulum configuration.")


@app.command("show")
def config_show() -> None:
    """Display the resolved configuration."""
    from triangulum.config.settings import get_settings

    settings = get_settings()
    console.print_json(settings.model_dump_json(indent=2))


@app.command("validate")
def config_validate() -> None:
    """Validate the configuration and report any errors."""
    try:
        from triangulum.config.settings import TriangulumSettings

        TriangulumSettings()
        console.print("[green]✓[/green] Configuration is valid.")
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        raise typer.Exit(1)


@app.command("init")
def config_init() -> None:
    """Create a .triangulum.toml template in the current directory."""
    from pathlib import Path

    template = """\
[ocr]
provider = "tesseract"
dpi = 300

[translation]
default_provider = "deepl"
fallback_provider = "llm"
use_memory = true
use_glossary = true

[publishing]
default_format = "pdf"
page_size = "A4"
font_family = "sans-serif"

[deepl]
free_tier = false
# api_key set via TRIANGULUM_DEEPL__API_KEY environment variable

[llm]
model = "gpt-4o-mini"
temperature = 0.1
"""
    target = Path(".triangulum.toml")
    if target.exists():
        console.print(f"[yellow]{target} already exists — not overwritten.[/yellow]")
        raise typer.Exit(1)
    target.write_text(template)
    console.print(f"[green]✓[/green] Created {target}")
