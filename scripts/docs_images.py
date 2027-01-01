"""The pictures in docs/images: python scripts/docs_images.py"""

import base64
from pathlib import Path

import pages
from playwright.sync_api import Browser, sync_playwright
from screenshot import show

FOLDER = Path(__file__).parents[1] / "docs/images"


def picture(browser: Browser, name: str, width: int, height: int, scheme: str = "light", **options: str) -> bytes:
    """One state of the example, with options of the theme."""
    from django.conf import settings
    from django.test import override_settings

    page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=scheme)
    with override_settings(DRF_TABLER={**settings.DRF_TABLER, **options}):
        [(_, state)] = pages.render([name])
    show(page, state)
    data = page.screenshot()
    page.close()
    return data


def collage(browser: Browser, name: str, columns: int, parts: list[tuple[str, bytes]]) -> None:
    """Several pictures beside each other, with an optional title each."""
    figures = "".join(
        f"<figure><img src='data:image/png;base64,{base64.b64encode(data).decode()}'>"
        f"{f'<figcaption>{title}</figcaption>' if title else ''}</figure>"
        for title, data in parts
    )
    page = browser.new_page(viewport={"width": 1600, "height": 100})
    page.set_content(
        f"""<style>
        body {{ display: grid; grid-template-columns: repeat({columns}, 1fr); gap: 16px; margin: 0; padding: 16px;
                background: #d4d4d8; font: 20px system-ui, sans-serif; text-align: center }}
        figure {{ margin: 0 }} img {{ display: block; width: 100%; border-radius: 8px }}
        figcaption {{ padding: 8px }}</style>{figures}"""
    )
    page.screenshot(path=FOLDER / f"{name}.png", full_page=True)
    page.close()
    print(FOLDER / f"{name}.png")


def main() -> None:
    from drf_tabler.kit import OPTIONS

    FOLDER.mkdir(parents=True, exist_ok=True)
    pages.setup()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        overview = [picture(browser, "detail", 1000, 900), picture(browser, "admin-list", 1000, 900, "dark")]
        collage(browser, "overview", 2, [("", data) for data in overview])
        if styles := OPTIONS.get("STYLE", (None, ()))[1]:
            parts = [(style, picture(browser, "admin-create", 620, 760, STYLE=style)) for style in styles]
            collage(browser, "styles", 4, parts)
        browser.close()


if __name__ == "__main__":
    main()
