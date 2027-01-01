"""The options in the setting `DRF_TABLER`."""

from typing import Any

from django.conf import settings

from .kit import OPTIONS as KIT_OPTIONS

SETTING = "DRF_TABLER"
SCHEMES = ("auto", "light", "dark")

DEFAULTS: dict[str, Any] = {
    # Shown in the bar and on the sign-in page. By default "Django REST framework", with a link to its site.
    "SITE_NAME": None,
    # The address of a picture, or its name among the static files. SITE_NAME becomes its text.
    "LOGO": None,
    # Where your own name and logo lead to
    "HOME_URL": "/",
    # "auto" follows the system of the visitor.
    "COLOR_SCHEME": "auto",
    # Own stylesheets, loaded after that of the theme: addresses, or names among the static files
    "STYLESHEETS": (),
    **{name: default for name, (default, _) in KIT_OPTIONS.items()},
}
# The values that an option can have, for those that have a list
CHOICES: dict[str, tuple[str, ...]] = {
    "COLOR_SCHEME": SCHEMES,
    **{name: choices for name, (_, choices) in KIT_OPTIONS.items()},
}


def given() -> dict[str, Any]:
    return getattr(settings, SETTING, None) or {}


def option(name: str) -> Any:
    return given().get(name, DEFAULTS[name])
