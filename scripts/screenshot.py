"""Pictures of the example: python scripts/screenshot.py FOLDER [--only login,email] [--scheme dark] [--width 375]"""

import argparse
import mimetypes
from pathlib import Path
from typing import Any

import pages
from playwright.sync_api import Page, Route, sync_playwright


def show(page: Page, state: Any) -> None:
    """Opens the HTML of a state. Static files come from the disk."""
    from django.contrib.staticfiles import finders

    def answer(route: Route) -> None:
        path = route.request.url.removeprefix("http://example.test")
        if not path.startswith("/static/"):
            return route.fulfill(body=state.html, content_type="text/html")
        file = finders.find(path.removeprefix("/static/"))
        return route.fulfill(path=file, content_type=mimetypes.guess_type(file)[0])

    page.unroute_all()
    page.route("**/*", answer)
    page.context.clear_cookies()
    page.goto(f"http://example.test{state.url}")
    if click := getattr(state, "click", ""):
        page.click(click, timeout=5000)
        page.wait_for_timeout(300)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.partition(":")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--only", help="states of example/states.py, separated by commas")
    parser.add_argument("--scheme", choices=["light", "dark"], default="light")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=800)
    parser.add_argument("--option", action="append", default=[], metavar="NAME=VALUE", help="an option of the theme")
    options = parser.parse_args()
    options.folder.mkdir(parents=True, exist_ok=True)
    pages.setup(**dict(option.split("=", 1) for option in options.option))
    wanted = options.only.split(",") if options.only else pages.names()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": options.width, "height": options.height},
            color_scheme=options.scheme,
            device_scale_factor=2,
        )
        for name, state in pages.render(wanted):
            show(page, state)
            page.screenshot(path=options.folder / f"{name}.png")
            print(options.folder / f"{name}.png")
        browser.close()


if __name__ == "__main__":
    main()
