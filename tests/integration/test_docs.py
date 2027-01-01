"""The examples in the documents work."""

import re
from pathlib import Path

import pytest

DOCS = Path(__file__).parents[2] / "docs"


def examples(name: str, language: str) -> list[str]:
    return re.findall(rf"```{language}\n(.*?)```", (DOCS / name).read_text("utf-8"), re.DOTALL)


@pytest.fixture
def own_templates(tmp_path, settings) -> Path:
    settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
    return tmp_path


def test_a_footer_below_every_page(content, visitor, own_templates):
    (own_templates / "rest_framework").mkdir()
    (own_templates / "rest_framework/api.html").write_text(examples("installation.md", "django")[0], "utf-8")
    for url in ("/", "/books/", "/books/1/"):
        html = visitor.get(url).text
        assert "Bookshop Ltd" in html
        assert "/drf_tabler/css/" in html


def test_the_options():
    from drf_tabler.conf import DEFAULTS

    text = (DOCS / "options.md").read_text("utf-8")
    assert set(re.findall(r"^\| `(\w+)`", text, re.MULTILINE)) == set(DEFAULTS)


def test_links_between_the_documents():
    root = DOCS.parent
    for path in [root / "README.md", root / "CHANGELOG.md", *DOCS.glob("*.md"), *(root / "specs").rglob("*.md")]:
        for link in re.findall(r"\]\((?!http|#)([^)#]+)", path.read_text("utf-8")):
            assert (path.parent / link).exists(), f"{path.name}: {link}"
