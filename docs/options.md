# Options

All options are in one setting. Every option can be left out.

```python
DRF_TABLER = {
    "SITE_NAME": "Bookshop",
    "LOGO": "bookshop/logo.svg",
    "HOME_URL": "/",
    "COLOR_SCHEME": "auto",
    "STYLESHEETS": ["bookshop/api.css"],
}
```

| Option | Default | |
|---|---|---|
| `SITE_NAME` | none | The name in the bar and on the sign-in page. Without it they say "Django REST framework" |
| `LOGO` | none | A picture in place of the name: its name among the static files, or an address. The name becomes its text for screen readers |
| `HOME_URL` | `"/"` | Where your name and logo lead to |
| `COLOR_SCHEME` | `"auto"` | `"light"` or `"dark"` for one look. `"auto"` follows the system of the visitor |
| `STYLESHEETS` | none | A list of your own stylesheets, loaded after that of the theme |

`manage.py check` finds unknown options and wrong values.

## Colours

Tabler takes its colours from variables that begin with `--tblr-`. Set them in a stylesheet of your own:

```css
/* bookshop/static/bookshop/api.css */
:root {
    --tblr-primary: #0f766e;
    --tblr-primary-rgb: 15, 118, 110;
    --tblr-border-radius: 2px;
}
```

[The documentation of Tabler](https://docs.tabler.io/) has the names.

