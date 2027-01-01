"""System checks for the settings."""

from collections.abc import Iterator
from typing import Any

from django.apps import apps
from django.core.checks import CheckMessage, Error, Warning, register

from .conf import CHOICES, DEFAULTS, SETTING, given


@register
def check_order(app_configs: Any = None, **kwargs: Any) -> list[CheckMessage]:
    """The theme stands before `rest_framework`."""
    names = [config.name for config in apps.get_app_configs()]
    if "rest_framework" in names and names.index("rest_framework") < names.index("drf_tabler"):
        return [
            Error(
                "'drf_tabler' stands after 'rest_framework' in INSTALLED_APPS, so the pages keep their look.",
                hint="Move 'drf_tabler' before 'rest_framework'.",
                id="drf_tabler.E001",
            )
        ]
    return []


@register
def check_options(app_configs: Any = None, **kwargs: Any) -> list[CheckMessage]:
    return list(_wrong_options())


def _wrong_options() -> Iterator[CheckMessage]:
    for name, value in given().items():
        if name not in DEFAULTS:
            yield Warning(
                f"{SETTING} has the unknown option {name!r}.",
                hint=f"The options are {', '.join(sorted(DEFAULTS))}.",
                id="drf_tabler.W001",
            )
        elif name in CHOICES and value not in CHOICES[name]:
            yield Error(
                f"{SETTING}[{name!r}] is {value!r}.",
                hint=f"It can be {', '.join(map(repr, CHOICES[name]))}.",
                id="drf_tabler.E002",
            )
        elif name == "STYLESHEETS" and isinstance(value, str):
            yield Error(
                f"{SETTING}['STYLESHEETS'] is a string, not a list.",
                hint=f"Write [{value!r}].",
                id="drf_tabler.E003",
            )
