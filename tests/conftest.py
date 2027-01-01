import pytest
from demo.data import fill
from django.test import Client


@pytest.fixture
def content(db, settings) -> None:
    """The books, authors and the user of the example."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    fill()


@pytest.fixture
def visitor() -> Client:
    return Client(headers={"accept": "text/html"})
