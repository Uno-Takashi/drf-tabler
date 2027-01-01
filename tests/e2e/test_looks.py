import pytest
from django.test import override_settings
from playwright.sync_api import expect

from .reading import faint_under_the_mouse

BACKGROUND = "getComputedStyle(document.body).backgroundColor"


@pytest.mark.parametrize("system", ["light", "dark"])
@pytest.mark.parametrize("name", ["list", "login"])
def test_a_fixed_scheme_wins_over_the_system(name, system, show, new_page):
    colours = {}
    for scheme in ("auto", "light", "dark"):
        page = new_page(color_scheme=system)
        with override_settings(DRF_TABLER={"COLOR_SCHEME": scheme}):
            show(page, name)
        button = page.locator(".btn").first.evaluate("element => getComputedStyle(element).backgroundColor")
        used = page.evaluate("getComputedStyle(document.documentElement).colorScheme")
        colours[scheme] = [page.evaluate(BACKGROUND), button, used]
    assert colours["auto"] == colours[system]
    assert colours["light"][0] != colours["dark"][0]
    assert [colours["light"][2], colours["dark"][2]] == ["light", "dark"]


@pytest.mark.parametrize("name", ["list", "login", "admin-list"])
def test_the_focus_can_be_seen(name, show, new_page):
    """Every stop of the Tab key looks different with the focus."""
    page = new_page()
    show(page, name)
    page.add_style_tag(content="*, ::before, ::after { transition: none !important }")
    look = """element => {
        const names = ["outline", "boxShadow", "borderColor", "backgroundColor", "backgroundImage"];
        const parts = [[element], [element, "::after"], [element.parentElement]];
        return JSON.stringify(parts.map((part) => names.map((name) => getComputedStyle(...part)[name])));
    }"""
    state = """element => JSON.stringify({
        element: element.outerHTML,
        focus: [document.hasFocus(), element.matches(":focus"), element.matches(":focus-visible")],
        active: document.activeElement.outerHTML.slice(0, 200),
    })"""
    stops = page.locator("a[href]:visible, button:visible, :is(input, select, textarea):visible")
    assert stops.count() >= 3
    for index in range(stops.count()):
        stop = stops.nth(index)
        page.evaluate("document.activeElement.blur()")
        before = stop.evaluate(look)
        page.keyboard.press("Shift")
        stop.focus()
        assert stop.evaluate(look) != before, stop.evaluate(state)


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", ["detail", "detail-delete", "admin-list", "login"])
def test_links_and_buttons_can_be_read_under_the_mouse(name, scheme, show, new_page):
    page = new_page(color_scheme=scheme)
    show(page, name)
    assert faint_under_the_mouse(page) == []


def test_a_stylesheet_of_the_project_wins(show, new_page):
    page = new_page()
    show(page, "list")
    page.add_style_tag(content="a, .btn, table, input { color: rgb(1, 2, 3) }")
    for selector in (".btn-primary", ".breadcrumb a", "input[name=title]"):
        expect(page.locator(selector).first).to_have_css("color", "rgb(1, 2, 3)")


def test_forced_colours(show, new_page):
    page = new_page(forced_colors="active")
    show(page, "login")
    assert page.locator(".btn").first.evaluate("element => getComputedStyle(element).borderStyle") != "none"
