"""The theme changes the head and the name of the site, and nothing else."""

import re

import pytest
from django.db import transaction
from django.test import Client
from states import STATES


def body(html: str) -> str:
    """The body, without what is another one each time."""
    text = html.partition("</head>")[2]
    text = re.sub(r"(csrfmiddlewaretoken[^>]*value=.|csrfToken\W+)\w+", r"\1", text)
    return " ".join(text.split())


@pytest.mark.parametrize("name", STATES)
def test_the_page_stays_as_it_is(name, content, plain, settings):
    settings.DRF_TABLER = {}
    with transaction.atomic():
        themed = STATES[name](Client()).html
        transaction.set_rollback(True)
    plain()
    original = STATES[name](Client()).html

    assert "/drf_tabler/css/" in themed
    assert "/drf_tabler/css/" not in original
    assert body(themed) == body(original)
    assert "bootstrap" not in themed.partition("</head>")[0]
