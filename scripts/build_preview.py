"""The example as static pages, to look at the theme without a server: python scripts/build_preview.py FOLDER"""

import argparse
import re
import shutil
from html import escape
from pathlib import Path

import pages

HERE = Path(__file__).parent / "preview"
INDEX = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>drf-tabler</title>
<link rel="stylesheet" href="{first}">
<link rel="stylesheet" href="preview/preview.css">
</head>
<body class="preview-index">
<h1>drf-tabler</h1>
<p>The browsable API of Django REST framework in the design of <a href="https://tabler.io">Tabler</a>.
Choose one to open it.
<a href="https://github.com/Uno-Takashi/drf-tabler">Source and documentation</a></p>
<ul>{entries}</ul>
</body>
</html>
"""
BAR = """<aside class="preview-bar" aria-label="Preview"><a href="../index.html">All pages</a>{choices}
<label>Colours <select data-preview="scheme"><option value="">System</option><option value="light">Light</option>
<option value="dark">Dark</option></select></label><output hidden>This is a preview. Nothing is sent.</output></aside>
<script src="../preview/preview.js"></script>"""


def stylesheets() -> list[str]:
    from drf_tabler.kit import OPTIONS

    return list(OPTIONS.get("STYLE", (None, ()))[1])


def static_page(html: str, addresses: dict[str, str]) -> str:
    """Static files and links to other states by relative addresses."""
    html = html.replace('"/static/', '"../static/')

    def link(match: re.Match[str]) -> str:
        name = addresses.get(match[1].partition("?")[0])
        return f'href="../{name}/index.html"' if name else 'href="../index.html"'

    html = re.sub(r'href="(/[^"]*)"', link, html)
    styles = stylesheets()
    choices = ""
    if styles:
        items = "".join(f"<option>{style}</option>" for style in styles)
        choices = f'<label>Style <select data-preview="style">{items}</select></label>'
    html = html.replace("</head>", '<link rel="stylesheet" href="../preview/preview.css"></head>')
    return html.replace("</body>", f"{BAR.format(choices=choices)}</body>")


def build(folder: Path) -> int:
    pages.setup()
    from django.contrib.staticfiles import finders

    shutil.rmtree(folder, ignore_errors=True)
    for app in ("drf_tabler", "rest_framework"):
        shutil.copytree(finders.find(app), folder / "static" / app)
    shutil.copytree(HERE, folder / "preview")
    states = list(pages.render(pages.names()))
    addresses: dict[str, str] = {}
    for name, page in states:
        addresses.setdefault(page.url, name)
    first = ""
    for name, page in states:
        text = static_page(page.html, addresses)
        first = first or re.search(r'href="\.\./(static/drf_tabler/[^"]+)"', text)[1]
        (folder / name).mkdir()
        (folder / name / "index.html").write_text(text, encoding="utf-8")
    entries = "".join(
        f'<li><a href="{name}/index.html">{escape(name.replace("-", " ").capitalize())}</a></li>' for name, *_ in states
    )
    (folder / "index.html").write_text(INDEX.format(entries=entries, first=first), encoding="utf-8")
    return len(states)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.partition(":")[0])
    parser.add_argument("folder", type=Path)
    print(f"{build(parser.parse_args().folder)} pages")
