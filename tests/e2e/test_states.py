"""Every page: nothing sticks out and everything can be read."""

import pytest
from states import STATES

WINDOWS = {"wide": {"width": 1280, "height": 800}, "phone": {"width": 360, "height": 740}}


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", STATES)
def test_state(name, scheme, window, show, new_page):
    axe = pytest.importorskip("axe_playwright_python.sync_playwright").Axe()
    page = new_page(viewport=WINDOWS[window], color_scheme=scheme, reduced_motion="reduce")
    show(page, name)
    page.wait_for_function("document.getAnimations().every(({ playState }) => playState !== 'running')")

    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page is wider than the window"
    results = axe.run(page, {"exclude": [".disabled"]}, {"runOnly": ["color-contrast", "link-in-text-block"]})
    assert results.violations_count == 0, results.generate_report()
