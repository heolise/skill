# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML>=6,<7"]
# ///

"""Render a structured video summary with the AnyDesign reading-report layout."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import yaml


COLOR_ROLES = {
    "canvas": "canvas", "surface": "surface", "text-primary": "ink", "text-muted": "muted",
    "section-number": "number", "rule": "rule", "callout-blue": "blue", "callout-mint": "mint",
    "note-paper": "paper", "note-fold": "fold-color", "diagram-header": "diagram-header",
    "diagram-border": "diagram-border", "diagram-connector": "diagram-line",
    "diagram-title": "diagram-title", "diagram-label": "diagram-label",
    "comparison-label": "comparison-label", "comparison-rule-blue": "comparison-blue",
    "comparison-rule-purple": "comparison-purple",
}
SPACING_ROLES = {
    "page-inset-inline": "page-inline", "page-inset-block": "page-block",
    "content-inset-inline": "reading-inline", "card-gap": "column-gap",
    "callout-padding": "callout-padding", "note-padding": "note-padding",
    "section-gap": "section-gap",
}
RADIUS_ROLES = {
    "page": "page-radius", "callout": "callout-radius", "structured-panel": "panel-radius",
    "note": "note-radius",
}
BLOCK_SIZES = {"compare": 2, "cards": 2, "branches": 3, "flow": 3}


def design_css(path: Path) -> str:
    frontmatter = re.match(r"\A---\s*\n(.*?)\n---(?:\n|\Z)", path.read_text(encoding="utf-8-sig"), re.S)
    if not frontmatter:
        raise ValueError("Expected an AnyDesign YAML frontmatter block in the design file")
    design = yaml.safe_load(frontmatter.group(1))
    if not isinstance(design, dict) or design.get("version") != "anydesign-1":
        raise ValueError("Expected an anydesign-1 reading-report design")

    tokens = {}
    for section, roles, pattern in (
        ("colors", COLOR_ROLES, r"#[0-9a-fA-F]{6}"),
        ("spacing", SPACING_ROLES, r"(?:0|[0-9]+(?:\.[0-9]+)?px)"),
        ("rounded", RADIUS_ROLES, r"(?:0|[0-9]+(?:\.[0-9]+)?px)"),
    ):
        values = design.get(section, {})
        for role, variable in roles.items():
            value = str(values.get(role, ""))
            if not re.fullmatch(pattern, value):
                raise ValueError(f"Missing or unsupported design token: {section}.{role}")
            tokens[variable] = value

    typography = design.get("typography", {})
    for role in ("display", "chapter", "chapter-number", "metric", "subheading", "body", "metadata", "footer"):
        settings = typography.get(role, {})
        for key, suffix, pattern in (
            ("fontSize", "size", r"[0-9]+(?:\.[0-9]+)?px"),
            ("lineHeight", "leading", r"[0-9]+(?:\.[0-9]+)?"),
            ("fontWeight", "weight", r"[1-9][0-9]{2}|1000"),
        ):
            value = str(settings.get(key, ""))
            if not re.fullmatch(pattern, value):
                raise ValueError(f"Missing or unsupported design token: typography.{role}.{key}")
            tokens[f"{role}-{suffix}"] = value
    font_stack = str(typography.get("display", {}).get("fontFamily", ""))
    if not re.fullmatch(r"""[\w ,.'"–-]+""", font_stack):
        raise ValueError("Missing or unsupported design token: typography.display.fontFamily")
    tokens["report-font"] = font_stack
    declarations = "\n".join(f"  --{name}: {value};" for name, value in tokens.items())
    base = (Path(__file__).resolve().parent.parent / "assets" / "reading-report.css").read_text(encoding="utf-8")
    return f":root {{\n{declarations}\n}}\n{base}"


def anchor(label: str, url: str, css_class: str = "") -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or any(ch.isspace() for ch in url):
        raise ValueError(f"Invalid source URL: {url}")
    attr = f' class="{css_class}"' if css_class else ""
    return f'<a{attr} href="{escape(url, quote=True)}">{escape(label)}</a>'


def render_block(block: dict) -> str:
    kind = block["type"]
    if kind in {"note", "callout"}:
        css_class = "paper-note" if kind == "note" else "callout"
        return f'<aside class="{css_class}"><h3>{escape(block["title"])}</h3><p>{escape(block["text"])}</p></aside>'

    items = [(escape(item["title"]), escape(item["text"])) for item in block.get("items", [])]
    if kind not in BLOCK_SIZES or len(items) != BLOCK_SIZES[kind]:
        raise ValueError(f"Unsupported report block or incorrect item count: {kind}")
    if kind == "compare":
        heading = f'<h3 class="rule-title">{escape(block["title"])}</h3>' if block.get("title") else ""
        columns = "".join(f"<div><dt>{title}</dt><dd>{text}</dd></div>" for title, text in items)
        return f'<div>{heading}<dl class="pair comparison">{columns}</dl></div>'
    if kind == "cards":
        first, second = items
        return (
            '<div class="pair">'
            f'<div class="callout mint"><h3>{first[0]}</h3><p>{first[1]}</p></div>'
            f'<div class="callout"><h3>{second[0]}</h3><p>{second[1]}</p></div></div>'
        )
    if kind == "branches":
        columns = "".join(f'<div class="branch-item"><h3>{title}</h3><p>{text}</p></div>' for title, text in items)
        return (
            f'<figure class="branch"><figcaption>{escape(block["title"])}</figcaption>'
            f'<div class="branch-grid">{columns}</div></figure>'
        )
    first, second, last = items
    return (
        '<div class="flow">'
        f'<div><span>{first[1]}</span><strong>{first[0]}</strong></div>'
        '<span class="flow-arrow" aria-hidden="true">→</span>'
        f'<div><span>{second[1]}</span><strong>{second[0]}</strong></div>'
        f'<div class="flow-outcome"><span>{last[1]}</span><strong><mark>{last[0]}</mark></strong></div></div>'
    )


def render_chapter(chapter: dict, number: int) -> str:
    paragraphs = [f"<p>{escape(text)}</p>" for text in chapter.get("paragraphs", [])]
    blocks = [render_block(block) for block in chapter.get("blocks", [])]
    if not paragraphs and not blocks:
        raise ValueError(f"Chapter {number} requires at least one paragraph or block")
    title = escape(chapter["title"])
    timestamp = chapter.get("time")
    if timestamp:
        title = f'{title} {anchor(timestamp["label"], timestamp["url"], "timestamp")}'
    body = "\n".join([*paragraphs, *blocks])
    return f"""<section class="chapter" aria-labelledby="chapter-{number}">
  <h2 id="chapter-{number}"><span class="chapter-number" aria-hidden="true">{number:02}</span><span>{title}</span></h2>
  {body}
</section>"""


def render(report: dict, css: str) -> str:
    if not report.get("chapters"):
        raise ValueError("The report requires at least one chapter")
    title = escape(report["title"])
    intro = escape(report["intro"])
    video = report.get("video", {})
    original = anchor("原视频", video["url"]) if video.get("url") else ""
    source_line = " · ".join(value for value in [escape(video.get("author", "")), escape(video.get("duration", "")), original] if value)
    header_source = f'<p class="source-line">{source_line}</p>' if source_line else ""
    sources = " · ".join(anchor(item["label"], item["url"]) for item in report.get("sources", []))
    sources_row = f"<p>{sources}</p>" if sources else ""
    chapters = "\n".join(render_chapter(chapter, number) for number, chapter in enumerate(report["chapters"], 1))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}｜视频总结</title>
<style>
{css}
</style>
</head>
<body>
<main class="report">
<article aria-labelledby="report-title">
  <header>
    <h1 id="report-title">{title}</h1>
    <p class="intro">{intro}</p>
    {header_source}
  </header>
  {chapters}
  <footer>
    <details>
      <summary>来源与处理说明</summary>
      <p>{escape(report["source_note"])}</p>
      {sources_row}
    </details>
    <p class="footer-line"><span>视频报告 · 速览</span>{original}</p>
  </footer>
</article>
</main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design", type=Path, required=True)
    parser.add_argument("--content", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing HTML report")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".html":
            raise ValueError("The output path must use the .html extension")
        if args.output.resolve() in {args.design.resolve(), args.content.resolve()}:
            raise ValueError("The output must differ from the two inputs")
        report = json.loads(args.content.read_text(encoding="utf-8-sig"))
        result = render(report, design_css(args.design))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w" if args.overwrite else "x", encoding="utf-8") as output:
            output.write(result)
    except (OSError, KeyError, TypeError, AttributeError, ValueError, yaml.YAMLError) as error:
        parser.exit(1, f"Could not render the report: {error}\n")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
