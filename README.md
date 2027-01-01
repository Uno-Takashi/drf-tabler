# drf-tabler

[![CI](https://github.com/Uno-Takashi/drf-tabler/actions/workflows/ci.yml/badge.svg)](https://github.com/Uno-Takashi/drf-tabler/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Funo-takashi.github.io%2Fdrf-tabler%2Fcoverage%2Fbadge.json)](https://uno-takashi.github.io/drf-tabler/coverage/)
[![PyPI](https://img.shields.io/pypi/v/drf-tabler)](https://pypi.org/project/drf-tabler/)

The [browsable API](https://www.django-rest-framework.org/topics/browsable-api/) of Django REST framework in the design
of [Tabler](https://tabler.io): lists, details, forms, filters, pages, the sign-in page and the pages of `AdminRenderer`.

![A detail page, and a list in dark mode](docs/images/overview.png)

- **One line to install.** The theme only replaces stylesheets. The HTML and the scripts are those of REST framework,
  and your own `rest_framework/api.html` keeps working.
- **Light and dark**, following the system of the visitor or fixed. The code in the answers has colours for both.
- **For phones, too**: buttons, forms, boxes and tables fit into a narrow window.
- **Tested** in Chromium, Firefox and WebKit: the contrast on all pages, the menus, tabs and boxes, and the look of the
  parts against Tabler itself.

[Look at all pages in the preview](https://uno-takashi.github.io/drf-tabler/).

## Installation

Python 3.10 or later, Django 5.2 or later, Django REST framework 3.15 or later.

```bash
pip install drf-tabler
```

Put the theme **before** `rest_framework`:

```python
INSTALLED_APPS = [
    "drf_tabler",
    # ...
    "rest_framework",
]
```

That is all. A few things are options:

```python
DRF_TABLER = {
    "SITE_NAME": "Bookshop",
    "COLOR_SCHEME": "dark",
}
```

## Documentation

- [Installation](docs/installation.md): requirements, own templates
- [Options](docs/options.md): name, logo, colours
- [How it works](docs/how-it-works.md): how the stylesheets are made
- [Limits](docs/limits.md): what the theme does not do
- [Development](docs/development.md): tests, architecture, releases
- [Changelog](CHANGELOG.md)

## Licence

MIT. Parts of Tabler and Bootstrap are included; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
This project is not connected with Tabler or Django REST framework.
