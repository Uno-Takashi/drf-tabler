"""Every page: it fits, and everything on it can be seen and read."""

import pytest
from states import STATES

from .reading import lost_fields, problems, texts, too_wide, undrawn

WINDOWS = {"wide": {"width": 1280, "height": 800}, "phone": {"width": 360, "height": 740}}


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", STATES)
def test_everything_can_be_read(name, scheme, window, show, new_page):
    page = new_page(viewport=WINDOWS[window], color_scheme=scheme, reduced_motion="reduce")
    show(page, name)
    assert problems(page, {"exclude": [".disabled"]}, ["color-contrast", "link-in-text-block"]) == []


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("name", STATES)
def test_the_same_can_be_seen(name, window, show, new_page, plain, settings):
    """Every text that can be seen in REST framework's own look, and no other. The closing sign may be an icon."""
    settings.DRF_TABLER = {}

    def look() -> tuple[list[tuple[str, str]], list[str]]:
        page = new_page(viewport=WINDOWS[window], reduced_motion="reduce")
        show(page, name)
        return texts(page), lost_fields(page)

    ours, our_lost = look()
    plain()
    theirs, their_lost = look()
    assert [field for field in our_lost if field not in their_lost] == []
    assert [text for text, _ in ours] == [text for text, _ in theirs]
    different = [
        f"{text}: {why or 'shown'}"
        for (text, why), (_, reason) in zip(ours, theirs, strict=True)
        if text != "×" and ((why and not reason) or (reason == "hidden" != why))
    ]
    assert different == []


@pytest.mark.parametrize("name", STATES)
def test_it_fits_every_window(name, show, new_page):
    page = new_page(reduced_motion="reduce")
    show(page, name)
    assert too_wide(page) == []


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", ["list", "admin-list", "admin-create"])
def test_icons_are_drawn(name, scheme, show, new_page):
    page = new_page(color_scheme=scheme, reduced_motion="reduce")
    show(page, name)
    box = ".modal:visible " if page.locator(".modal:visible").count() else ""
    icons = f"{box}:is(.glyphicon, .caret, .close, .btn-close)"
    assert page.locator(icons).filter(visible=True).count()
    assert undrawn(page, icons) == []
