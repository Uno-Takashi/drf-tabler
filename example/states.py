"""Every kind of page of the browsable API, and what opens on it. For the tests, the pictures and the preview."""

from collections.abc import Callable
from typing import Any, NamedTuple

from demo.models import Book
from django.contrib.auth.models import User
from django.test import Client


class Page(NamedTuple):
    url: str
    html: str
    # What to click on after the page has loaded
    click: str = ""


def show(client: Client, url: str, click: str = "", data: dict[str, Any] | None = None) -> Page:
    headers = {"accept": "text/html"}
    response = client.get(url, headers=headers) if data is None else client.post(url, data, headers=headers)
    return Page(url, response.content.decode(), click)


def opener(box: str) -> str:
    """The button that opens a box, in both markups of REST framework (Bootstrap 3 and 5)."""
    return f'button:is([data-target="#{box}"], [data-bs-target="#{box}"])'


STATES: dict[str, Callable[[Client], Page]] = {}


def state(name: str, url: str, click: str = "", *, user: str = "ada", data: dict[str, Any] | None = None) -> None:
    def function(client: Client) -> Page:
        if user:
            client.force_login(User.objects.get(username=user))
        return show(client, url.replace("BOOK", str(Book.objects.get(title="Frankenstein").pk)), click, data)

    STATES[name] = function


state("root", "/")
state("list", "/books/")
state("list-visitor", "/books/", user="")
state("list-raw", "/books/", 'a[name="raw-tab"]')
state("list-error", "/books/", data={"title": "", "price": "a lot"})
state("list-user-menu", "/books/", ".navbar .dropdown-toggle")
state("list-formats", "/books/", ".format-selection .dropdown-toggle")
state("list-filters", "/books/", opener("filtersModal"))
state("list-actions", "/books/", "#extra-actions-menu")
state("detail", "/books/BOOK/")
state("detail-delete", "/books/BOOK/", opener("deleteModal"))
state("cursor", "/authors/")
state("fields", "/order/", user="")
state("fields-error", "/order/", user="", data={"copies": "0", "speed": "slow"})
state("not-found", "/books/0/", user="")
state("forbidden", "/books/", user="", data={"title": "A"})
state("own-page", "/own-page/", user="")
state("login", "/session/login/", user="")
state("login-error", "/session/login/", user="", data={"username": "ada", "password": "wrong"})
state("admin-list", "/books/?format=admin")
state("admin-create", "/books/?format=admin", opener("createModal"))
state("admin-detail", "/books/BOOK/?format=admin")
state("admin-edit", "/books/BOOK/?format=admin", opener("editModal"))
state("admin-nested", "/order/?format=admin", user="")
state("admin-error", "/books/?format=admin", data={"title": "", "price": "a lot"})
