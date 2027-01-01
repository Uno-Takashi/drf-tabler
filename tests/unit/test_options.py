import pytest

from drf_tabler import checks, conf
from drf_tabler.templatetags import drf_tabler as tags


@pytest.fixture
def options(settings):
    def change(**values):
        settings.DRF_TABLER = values

    change()
    return change


def test_defaults(options):
    theme = tags.theme()
    assert theme["site_name"] == ""
    assert theme["home_url"] == "/"
    assert theme["scheme"] == "light dark"
    assert theme["logo"] == ""
    assert len(theme["stylesheets"]) == 1


def test_own_values(options):
    options(
        SITE_NAME="Shop",
        LOGO="shop/logo.svg",
        HOME_URL="/start/",
        COLOR_SCHEME="dark",
        STYLESHEETS=["shop/api.css", "https://example.com/a.css"],
    )
    theme = tags.theme()
    assert theme["site_name"] == "Shop"
    assert theme["logo"] == "/static/shop/logo.svg"
    assert theme["home_url"] == "/start/"
    assert theme["scheme"] == "dark"
    assert theme["stylesheets"][1:] == ["/static/shop/api.css", "https://example.com/a.css"]


def test_checks_accept_the_defaults(options):
    options(**conf.DEFAULTS)
    assert checks.check_options() == []


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ({"SITENAME": "Shop"}, "drf_tabler.W001"),
        ({"COLOR_SCHEME": "black"}, "drf_tabler.E002"),
        ({"STYLESHEETS": "shop/api.css"}, "drf_tabler.E003"),
    ],
)
def test_checks_find_mistakes(options, values, expected):
    options(**values)
    assert [message.id for message in checks.check_options()] == [expected]


def test_checks_accept_this_order():
    assert checks.check_order() == []


def test_checks_find_the_wrong_order(monkeypatch):
    class App:
        def __init__(self, name):
            self.name = name

    monkeypatch.setattr(checks.apps, "get_app_configs", lambda: [App("rest_framework"), App("drf_tabler")])
    assert [message.id for message in checks.check_order()] == ["drf_tabler.E001"]
