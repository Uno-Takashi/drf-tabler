import pytest
from demo.data import fill
from django.template import engines
from django.test import Client


@pytest.fixture
def content(db, settings) -> None:
    """The books, authors and the user of the example."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    fill()


@pytest.fixture
def visitor() -> Client:
    return Client(headers={"accept": "text/html"})


@pytest.fixture
def plain(settings):
    """REST framework without the theme."""

    def switch() -> None:
        settings.INSTALLED_APPS = [name for name in settings.INSTALLED_APPS if name != "drf_tabler"]
        for engine in engines.all():
            for loader in engine.engine.template_loaders:
                loader.reset()

    return switch
