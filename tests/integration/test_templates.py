"""Own templates and options, and what has to change here when REST framework changes."""

import re
from pathlib import Path

import pytest
import rest_framework
from django.test import override_settings

import drf_tabler

THEIRS = Path(rest_framework.__file__).parent
OURS = Path(drf_tabler.__file__).parent

# Class names without a rule: hooks of scripts, and words that say nothing about the look.
KNOWN = {
    *(
        "button-form",
        "clearfix",
        "content",
        "control-group",
        "error",
        "wrapper",
        "fade",
        "js-tooltip",
        "form-horizontal",
    ),
    *("form-actions-no-box", "textinput", "textInput", "form", "form-switcher", "tabbable", "tab-pane", "active"),
    # Bootstrap 3
    *("container-fluid", "row-fluid", "nav", "navbar-inverse", "navbar-static-top", "col-xs-1", "input-group-btn"),
    # Bootstrap 5
    *("bg-light", "shadow-sm", "rounded", "border", "col-1", "col-sm-8", "col-md-6", "col-lg-4", "row", "mt-4", "mb-0"),
    *("mb-3", "me-2", "ms-auto", "p-3", "d-block", "fs-4", "fixed-top", "navbar-dark", "navbar-expand", "nav-item"),
    *("nav-link", "page-item", "page-link", "breadcrumb-item", "dropdown-menu-end", "dropdown-toggle-split"),
    *("list-group-item-action", "form-control-plaintext", "justify-content-center"),
    # Both
    *("previous", "next", "table-striped", "format-selection", "meta", "nocode"),
}


def test_every_class_of_rest_framework_has_a_rule():
    styles = "".join(path.read_text("utf-8") for path in OURS.rglob("*.css"))
    rules = set(re.findall(r"\.(-?[a-zA-Z][\w-]*)", styles))
    used = set()
    files = [*(THEIRS / "templates").rglob("*.html"), THEIRS / "templatetags/rest_framework.py"]
    for path in files:
        if "docs" in path.parts:
            continue
        text = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", " ", path.read_text("utf-8"))
        for value in re.findall(r"""class=(?:"([^"]*)"|'([^']*)')""", text):
            used.update("".join(value).split())
    assert {name for name in used if re.fullmatch(r"[a-zA-Z][\w-]*", name)} - rules - KNOWN == set()


@pytest.fixture
def own_templates(tmp_path, settings) -> Path:
    settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
    (tmp_path / "rest_framework").mkdir()
    return tmp_path / "rest_framework"


def test_templates_of_the_project_keep_the_theme(content, visitor, own_templates):
    """The two that REST framework describes for changes."""
    source = '{% extends "rest_framework/base.html" %}{% block bootstrap_theme %}<link href="own.css">{% endblock %}'
    (own_templates / "api.html").write_text(source, "utf-8")
    source = '{% extends "rest_framework/login_base.html" %}{% block branding %}<h3>Mine</h3>{% endblock %}'
    (own_templates / "login.html").write_text(source, "utf-8")
    page = visitor.get("/books/").text
    assert page.index("/drf_tabler/css/") < page.index("own.css")
    page = visitor.get("/session/login/").text
    assert "/drf_tabler/css/" in page
    assert "<h3>Mine</h3>" in page


def test_the_name_and_the_logo(content, visitor):
    pages = ("/books/", "/books/?format=admin", "/session/login/")
    with override_settings(DRF_TABLER={"SITE_NAME": "Shop & Co", "LOGO": "/logo.svg", "HOME_URL": "/start/"}):
        for url in pages:
            assert '<img src="/logo.svg" alt="Shop &amp; Co">' in visitor.get(url).text
        assert '<a class="navbar-brand" href="/start/">' in visitor.get("/books/").text
    with override_settings(DRF_TABLER={}):
        for url in pages:
            assert "Django REST framework" in visitor.get(url).text


def test_the_scheme_and_own_stylesheets(content, visitor):
    with override_settings(DRF_TABLER={"COLOR_SCHEME": "dark", "STYLESHEETS": ["own.css"]}):
        html = visitor.get("/books/").text
    assert '<meta name="color-scheme" content="dark">' in html
    assert html.index("/drf_tabler/css/") < html.index("/static/own.css")
