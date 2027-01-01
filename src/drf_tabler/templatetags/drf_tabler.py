"""What the templates of the theme need."""

from typing import Any

from django import template
from django.templatetags.static import static

from ..conf import option
from ..kit import stylesheet

register = template.Library()


def _address(name: str) -> str:
    """Static files by name; addresses stay as they are."""
    return name if name.startswith(("/", "http://", "https://", "data:")) else static(name)


@register.simple_tag
def theme() -> dict[str, Any]:
    """`{% theme as theme %}`: the options for the templates."""
    logo, scheme = option("LOGO"), option("COLOR_SCHEME")
    return {
        "site_name": option("SITE_NAME") or "",
        "logo": _address(logo) if logo else "",
        "home_url": option("HOME_URL"),
        "scheme": "light dark" if scheme == "auto" else scheme,
        "stylesheets": [static(stylesheet(option)), *map(_address, option("STYLESHEETS"))],
    }
