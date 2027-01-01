# Installation

| | Versions |
|---|---|
| Python | 3.10 to 3.15, PyPy 3.11 |
| Django | 5.2, 6.0, 6.1 |
| Django REST framework | 3.15 or later, tested with 3.15, 3.16, 3.17 and the newest |

1. `pip install drf-tabler`
2. Put `"drf_tabler"` before `"rest_framework"` in `INSTALLED_APPS`. Django takes a template from the first app that has
   it.
3. For production, run `manage.py collectstatic` as usual.

`manage.py check` reports a wrong order (`drf_tabler.E001`) and mistakes in the [options](options.md).

The theme is for people who open the API in a browser. Answers in JSON stay as they are.

## Own templates

REST framework describes [templates](https://www.django-rest-framework.org/topics/browsable-api/#customizing) that a
project can write. They work as before and get the look of the theme:

```django
{# templates/rest_framework/api.html #}
{% extends "rest_framework/base.html" %}
{% block content %}
    {{ block.super }}
    <footer>Bookshop Ltd</footer>
{% endblock %}
```

The block `bootstrap_theme` is empty here and stands after the stylesheet of the theme, so it is a place for a stylesheet
of your own. The option `STYLESHEETS` does the same for all pages without a template. The class names of Bootstrap that
REST framework uses have the look of the theme in your pages, too, for example `btn btn-primary` and `table`. Others
have none, because the stylesheet of Bootstrap is not loaded.

A template with the name `rest_framework/base.html` in your project takes the place of this theme.
