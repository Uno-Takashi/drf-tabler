"""What a visitor can read on a page."""

from base64 import b64encode
from pathlib import Path
from typing import Any

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Locator, Page

AXE = Axe()
SCRIPT = (Path(__file__).parent / "reading.js").read_text("utf-8")
STILL = """
*, ::before, ::after { transition: none !important; animation: none !important }
* { pointer-events: auto !important }
[data-measured] option { color: transparent !important }
[data-measured], [data-measured]::placeholder {
  -webkit-text-fill-color: transparent !important;
  text-shadow: none !important;
}
"""


def prepare(page: Page) -> None:
    if not page.evaluate("'reading' in window"):
        page.add_style_tag(content=STILL)
        page.evaluate(SCRIPT)


def faint(page: Page, selector: str, pseudo: str = "") -> list[str]:
    """Measures the text of an element on a picture of what is behind it."""
    place = page.evaluate("selector => reading.place(selector)", selector)
    if place is None:
        return []
    picture = b64encode(page.screenshot(clip=place)).decode()
    return list(filter(None, [page.evaluate("values => reading.faint(values)", [selector, pseudo, picture])]))


def problems(page: Page, context: Any = None, rules: list[str] | None = None, *, hints: bool = True) -> list[str]:
    """What axe finds. Contrasts that it cannot tell, as on a gradient, and those of hints are measured here."""
    prepare(page)
    options = {"resultTypes": ["violations", "incomplete"], **({"runOnly": rules} if rules else {})}
    results = AXE.run(page, context, options).response
    found = [
        f"{rule['id']}: {node['target']} {node['failureSummary']}"
        for rule in results["violations"]
        for node in rule["nodes"]
    ]
    unsure = [
        node["target"][0] for rule in results["incomplete"] if rule["id"] == "color-contrast" for node in rule["nodes"]
    ]
    for selector in page.evaluate("selectors => reading.kinds(selectors)", unsure):
        found += faint(page, selector)
    for selector in page.evaluate("reading.hints()") if hints else []:
        found += faint(page, selector, "::placeholder")
    return found


def undrawn(page: Page, selector: str) -> list[str]:
    """Icons, logos and the like that are missing, or that cannot be told from what is behind them."""
    prepare(page)
    found = []
    for icon in page.locator(selector).all():
        if not icon.evaluate("icon => icon.parentElement.checkVisibility({ visibilityProperty: true })"):
            continue
        contrast = 0
        if icon.is_visible():
            icon.evaluate("icon => icon.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' })")
            picture = b64encode(icon.screenshot()).decode()
            contrast = page.evaluate("picture => reading.drawn(picture)", picture)
        found += [f"contrast {contrast:.2f}: {icon.evaluate('icon => icon.outerHTML')[:90]}"] if contrast < 3 else []
    return found


def texts(page: Page) -> list[tuple[str, str]]:
    """Every text in the order of the page, and why it cannot be seen: empty for one that can."""
    prepare(page)
    return [tuple(pair) for pair in page.evaluate("reading.texts()")]


def too_wide(page: Page) -> list[int]:
    """The windows that the page does not fit."""
    prepare(page)
    found = []
    for width in (320, 480, 640, 768, 900, 1024, 1280, 1920):
        page.set_viewport_size({"width": width, "height": 800})
        found += [width] if page.evaluate("reading.spills()") else []
    return found


def lost_fields(page: Page) -> list[str]:
    """Fields that cannot be seen, and why."""
    prepare(page)
    return [f"{name}: {why}" for name, why in page.evaluate("reading.fields()") if why]


def faint_under_the_mouse(page: Page) -> list[str]:
    """Links and buttons, one of each kind, whose text has too little contrast while the mouse is on them."""
    kind = """element => element.parentElement.className + " " + element.cloneNode().outerHTML
        .replace(/ (href|id|title|name|value|aria-label|data-target|data-original-title)="[^"]*"/g, "")"""
    prepare(page)
    kinds: dict[str, Locator] = {}
    stops = ":is(a[href], button, input[type=submit]):not(.disabled, .disabled *, :disabled):visible"
    for stop in page.locator(stops).all():
        kinds.setdefault(stop.evaluate(kind), stop)
    assert kinds, "The page has no links and buttons"
    found = []
    for stop in kinds.values():
        stop.evaluate("element => element.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' })")
        stop.hover(force=True)
        stop.evaluate("element => element.dataset.stop = ''")
        found += problems(page, "[data-stop]", ["color-contrast"], hints=False)
        stop.evaluate("element => delete element.dataset.stop")
    return found
