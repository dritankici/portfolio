from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, PackageLoader, select_autoescape

from triangulum.models.document import TranslatedDocument
from triangulum.models.publishing import PublishSpec


def _get_env(custom_templates_dir: Path | None = None) -> Environment:
    if custom_templates_dir and custom_templates_dir.exists():
        loader = FileSystemLoader(str(custom_templates_dir))
    else:
        loader = PackageLoader("triangulum.publishing", "templates")
    return Environment(loader=loader, autoescape=select_autoescape(["html"]))


def render_html(
    doc: TranslatedDocument,
    spec: PublishSpec,
    template_name: str = "base.html.j2",
    custom_templates_dir: Path | None = None,
) -> str:
    env = _get_env(custom_templates_dir)
    template = env.get_template(template_name)

    pages = []
    for page in doc.digitalised.pages:
        translated_units = doc.get_translated_page(page.number)
        unit_map = {u.block_id: u.translated_text for u in translated_units}
        blocks = []
        for block in page.blocks:
            blocks.append(
                {
                    "id": block.id,
                    "text": unit_map.get(block.id, block.text),
                    "type": block.block_type,
                }
            )
        pages.append({"number": page.number, "blocks": blocks})

    title = spec.title or doc.digitalised.raw.metadata.get("title", "Document")
    author = spec.author or doc.digitalised.raw.metadata.get("author", "")

    return template.render(
        title=title,
        author=author,
        language=spec.language,
        font_family=spec.font_family,
        font_size_pt=spec.font_size_pt,
        pages=pages,
        spec=spec,
    )
