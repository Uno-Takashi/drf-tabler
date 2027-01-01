"""Tests in a real browser: `E2E_BROWSER` is `chromium`, `firefox` or `webkit`, the engine of Safari."""

import os
from collections.abc import Callable

import pytest
from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import Client
from playwright.sync_api import BrowserContext, Page, expect, sync_playwright
from states import STATES

BROWSER = os.environ.get("E2E_BROWSER", "chromium")
PATIENCE = 15_000
expect.set_options(timeout=PATIENCE)


def pytest_collection_modifyitems(items):
    for item in items:
        if "/e2e/" in item.path.as_posix():
            item.add_marker(pytest.mark.e2e)


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """Pages can read from the database while another request writes."""
    with django_db_blocker.unblock(), connection.cursor() as cursor:
        cursor.execute("PRAGMA journal_mode=WAL")
        assert cursor.fetchone() == ("wal",)


@pytest.fixture(scope="session")
def browser():
    os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
    with sync_playwright() as playwright:
        browser = getattr(playwright, BROWSER).launch()
        yield browser
        browser.close()
    del os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"]


@pytest.fixture
def new_page(browser):
    """Opens a page in a window of its own. An error in its console fails the test."""
    contexts: list[BrowserContext] = []
    problems: list[str] = []

    def open_window(**options) -> Page:
        context = browser.new_context(**{"viewport": {"width": 1280, "height": 800}, "locale": "en", **options})
        contexts.append(context)
        page = context.new_page()
        page.on("pageerror", lambda error: problems.append(str(error)))
        page.on("console", lambda message: message.type == "error" and problems.append(message.text))
        page.set_default_timeout(PATIENCE)
        return page

    yield open_window
    for context in contexts:
        context.close()
    assert problems == []


@pytest.fixture
def show(content) -> Callable[[Page, str], None]:
    """Shows a state of the example in a window. Its page is made here and its files come from the disk."""

    def show(page: Page, name: str) -> None:
        state = STATES[name](Client())

        def answer(route):
            path = route.request.url.removeprefix("http://example.test").partition("?")[0]
            if path.startswith(settings.STATIC_URL):
                file = finders.find(path.removeprefix(settings.STATIC_URL))
                route.fulfill(path=file) if file else route.fulfill(status=404)
            else:
                route.fulfill(body=state.html, content_type="text/html")

        page.route("**/*", answer)
        page.goto(f"http://example.test{state.url}")
        if page.locator(".form-switcher").count():
            page.locator(".tab-pane.active").wait_for()
        if page.locator("#errorModal").count():
            page.evaluate("$('#errorModal').modal('show')")
        if state.click:
            page.locator(state.click).dispatch_event("click")
        if page.locator("body.modal-open").count():
            page.locator(".modal:is(.in, .show)").wait_for()
        page.wait_for_function("document.getAnimations().every(({ playState }) => playState !== 'running')")

    return show
