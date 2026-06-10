from __future__ import annotations

import typer

from triangulum import __version__

app = typer.Typer(
    name="triangulum",
    help="Unified document pipeline: digitalise → translate → publish.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"triangulum {__version__}")
        raise typer.Exit()


@app.callback()
def callback(
    version: bool = typer.Option(
        False, "--version", "-V", callback=_version_callback, is_eager=True, help="Show version."
    ),
) -> None:
    pass


# Sub-command groups
from triangulum.cli import digitalise as _d  # noqa: E402
from triangulum.cli import translate as _t  # noqa: E402
from triangulum.cli import publish as _p  # noqa: E402
from triangulum.cli import pipeline as _pl  # noqa: E402
from triangulum.cli import config_cmd as _c  # noqa: E402

app.add_typer(_d.app, name="digitalise")
app.add_typer(_t.app, name="translate")
app.add_typer(_p.app, name="publish")
app.add_typer(_pl.app, name="run")
app.add_typer(_c.app, name="config")


def main() -> None:
    app()
