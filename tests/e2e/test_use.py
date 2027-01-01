"""The scripts of REST framework and Bootstrap work with the theme, against a real server.

The boxes of version 3.18 keep `aria-hidden="true"` when they are open, so their buttons are looked for by text.
"""

import re

import pytest
from demo.data import PASSWORD
from demo.models import Book
from playwright.sync_api import expect


@pytest.fixture
def page(content, live_server, new_page):
    """A window in which ada has signed in."""
    page = new_page()
    page.goto(f"{live_server.url}/books/")
    page.get_by_role("link", name="Log in").click()
    page.get_by_label("Username").fill("ada")
    page.get_by_label("Password").fill(PASSWORD)
    page.get_by_role("button", name="Log in").click()
    expect(page.locator("h1")).to_have_text("Book List")
    return page


def test_add_change_and_delete(page):
    form = page.locator("#post-object-form")
    form.locator("[name=title]").fill("Valperga")
    form.locator("[name=price]").fill("12.50")
    with page.expect_navigation():
        form.get_by_role("button", name="POST").click()
    expect(page.locator(".response-info")).to_contain_text("HTTP 201 Created")
    book = Book.objects.get(title="Valperga")

    page.goto(re.sub(r"/books/.*", f"/books/{book.pk}/", page.url))
    form = page.locator("#put-object-form")
    form.locator("[name=title]").fill("Valperga, a novel")
    form.get_by_role("button", name="PUT").click()
    expect(page.locator(".response-info")).to_contain_text("Valperga, a novel")

    box = page.locator("#deleteModal")
    expect(box).to_be_hidden()
    page.get_by_role("button", name="DELETE").click()
    expect(box).to_be_visible()
    box.locator("button", has_text="Cancel").click()
    expect(box).to_be_hidden()
    page.get_by_role("button", name="DELETE").click()
    box.locator("button", has_text="Delete").click()
    expect(page.locator(".response-info")).to_contain_text("HTTP 204 No Content")
    assert not Book.objects.filter(pk=book.pk).exists()


def test_search_order_and_pages(page):
    page.get_by_role("button", name="Filters").click()
    box = page.locator("#filtersModal")
    expect(box).to_be_visible()
    box.locator("[name=search]").fill("the")
    box.locator("button", has_text="Search").click()
    expect(page.locator(".request-info")).to_contain_text("search=the")

    page.goto(page.url.partition("?")[0])
    page.locator(".pagination a", has_text="2").first.click()
    expect(page.locator(".request-info")).to_contain_text("page=2")
    expect(page.locator(".pagination li.active")).to_have_text("2")


def test_menus_and_tabs(page):
    menu = page.locator(".format-selection .dropdown-menu")
    expect(menu).to_be_hidden()
    page.locator(".format-selection .dropdown-toggle").click()
    expect(menu).to_be_visible()
    window = page.viewport_size["width"]
    place = menu.bounding_box()
    assert place["x"] >= 0
    assert place["x"] + place["width"] <= window
    page.locator("h1").click()
    expect(menu).to_be_hidden()

    raw, html = page.locator("#post-generic-content-form"), page.locator("#post-object-form")
    expect(raw).to_be_hidden()
    page.get_by_text("Raw data").click()
    expect(raw).to_be_visible()
    expect(html).to_be_hidden()

    page.locator(".navbar .dropdown-toggle").click()
    page.get_by_text("Log out").click()
    expect(page.get_by_role("link", name="Log in")).to_be_visible()


def test_the_admin_pages(page):
    page.goto(f"{page.url}?format=admin")
    page.get_by_role("button", name="Create").click()
    box = page.locator("#createModal")
    expect(box).to_be_focused()
    box.locator("[name=title]").fill("Falkner")
    box.locator("[name=price]").fill("9")
    box.locator("button", has_text="Save").click()
    expect(page.locator("#createModal")).to_be_hidden()
    assert Book.objects.filter(title="Falkner").exists()


def test_a_tooltip(page):
    page.get_by_role("button", name="OPTIONS").hover()
    tip = page.locator(".tooltip")
    expect(tip).to_have_text("Make an OPTIONS request on the Book List resource")
    expect(tip).to_have_css("opacity", "1")
