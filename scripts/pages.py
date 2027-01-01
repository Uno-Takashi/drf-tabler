"""The states of the example as HTML, without a server."""

import os
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parents[1]


def setup(**options: str) -> None:
    """Starts Django with an empty database in memory, and the options of the theme."""
    sys.path.insert(0, str(ROOT / "example"))
    os.environ["DJANGO_SETTINGS_MODULE"] = "settings"
    os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
    import django
    from django.conf import settings

    settings.DATABASES["default"]["NAME"] = "file:pages?mode=memory&cache=shared"
    settings.DRF_TABLER = {**settings.DRF_TABLER, **options}
    django.setup()
    from django.test.utils import setup_test_environment

    setup_test_environment(debug=False)
    from demo.data import fill
    from django.core.management import call_command

    call_command("migrate", verbosity=0)
    fill()


def names() -> list[str]:
    from states import STATES

    return list(STATES)


def render(wanted: Iterable[str]) -> Iterator[tuple[str, Any]]:
    """The names of states and their pages. No state sees what another one has changed."""
    from django.core.cache import cache
    from django.db import transaction
    from django.test import Client
    from states import STATES

    for name in wanted:
        cache.clear()
        with transaction.atomic():
            page = STATES[name](Client())
            transaction.set_rollback(True)
        yield name, page
