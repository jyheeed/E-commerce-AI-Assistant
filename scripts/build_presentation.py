"""Build the standalone 14-slide HTML deck from editable UTF-8 JSON, offline."""

import argparse
import html
import json
from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "docs/presentation/style.css").read_text(
    encoding="utf-8"
)
JS = (Path(__file__).resolve().parents[1] / "docs/presentation/navigation.js").read_text(
    encoding="utf-8"
)


def build(source: Path, output: Path) -> None:
    """Render editable content with no network request or external runtime."""
    slides = json.loads(source.read_text(encoding="utf-8"))
    if not 12 <= len(slides) <= 15:
        raise ValueError("The academic deck requires 12 to 15 slides")
    sections = []
    for number, slide in enumerate(slides, 1):
        escape = html.escape
        items = slide["items"]
        if slide["kind"] == "stats":
            body = (
                '<div class="numbers">'
                + "".join(
                    '<div class="stat"><strong>'
                    + escape(item.split("|")[0])
                    + "</strong><span>"
                    + escape(item.split("|")[1])
                    + "</span></div>"
                    for item in items
                )
                + "</div>"
            )
        elif slide["kind"] == "architecture":
            nodes = '<span class="arrow" aria-hidden="true">→</span>'.join(
                '<span class="node">' + escape(node) + "</span>" for node in items[0].split("|")
            )
            body = (
                '<div class="flow">'
                + nodes
                + "</div><ul>"
                + "".join("<li>" + escape(item) + "</li>" for item in items[1:])
                + "</ul>"
            )
        else:
            body = "<ul>" + "".join("<li>" + escape(item) + "</li>" for item in items) + "</ul>"
        sections.append(
            '<section class="slide '
            + escape(slide["kind"])
            + '" aria-label="Diapositive '
            + str(number)
            + '"><div class="eyebrow">'
            + escape(slide["eyebrow"])
            + "</div><h1>"
            + escape(slide["title"])
            + '</h1><div class="subtitle">'
            + escape(slide["subtitle"])
            + "</div>"
            + body
            + '<aside class="notes">'
            + escape(slide["note"])
            + "</aside><footer><span>E-COMMERCE INTELLIGENCE"
            + "</span><span>"
            + str(number).zfill(2)
            + " / "
            + str(len(slides))
            + "</span></footer></section>"
        )
    document = (
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>E-commerce Intelligence — Soutenance</title><style>"
        + CSS
        + '</style></head><body><main class="deck">'
        + "".join(sections)
        + '</main><nav class="controls" aria-label="Navigation des diapositives">'
        '<button id="prev" aria-label="Diapositive précédente">←</button>'
        '<span id="counter" aria-live="polite"></span>'
        '<button id="next" aria-label="Diapositive suivante">→</button>'
        '<button id="notes">Notes</button><button id="print">Imprimer / PDF</button>'
        "</nav><script>" + JS + "</script></body></html>"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding="utf-8", newline="\n")
    print(json.dumps({"slides": len(slides), "output": str(output), "format": "standalone_html"}))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("docs/presentation/slides.json"))
    parser.add_argument("--output", type=Path, default=Path("docs/presentation/index.html"))
    args = parser.parse_args()
    build(args.source, args.output)


if __name__ == "__main__":
    main()
