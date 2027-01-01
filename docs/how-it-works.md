# How it works

## Templates

`rest_framework/base.html`, `admin.html` and `login_base.html` in this package extend the templates of REST framework
with the same names. They replace two blocks: `style`, for the stylesheet, and `branding`, for the name. Everything else
stays. A test compares the HTML of every page with and without the theme.

The pages also keep the script of Bootstrap, which opens menus, tabs and boxes. Its stylesheets are not loaded.

## Stylesheets

A page loads one stylesheet. `frontend/build.mjs` makes it from the npm package of Tabler:

1. It takes the finished stylesheet of Tabler, which contains Bootstrap.
2. The rules move to the class names in the pages. `kit.mjs` says which part of Tabler goes where, for example its
   outline button to the *Filters* button. The declarations stay as they are. Rules for parts that REST framework does
   not have are dropped.
3. The two ways to a dark page, the system and the option `COLOR_SCHEME`, are written into the selectors. The option
   stands in `<meta name="color-scheme">`, because a template cannot reach the `<html>` element.
4. Four cascade layers put the parts in order:

| Layer | |
|---|---|
| `base` | The rules of Tabler for plain elements, such as its reset |
| `frame` | `frame.css`: where the parts of the page stand, and parts that Tabler does not have |
| `kit` | The components of Tabler |
| `theme` | `fit.css`: sizes that have to hold against these. `theme.css`: the colours of Tabler for the frame |

A stylesheet of your project has no layer, so it wins against all of them, also with a simple selector.

## Two markups

REST framework 3.18 has the class names of Bootstrap 3. Its main branch has moved to Bootstrap 5. `names.mjs` lists both
for each part, and the stylesheet has the rules for both, so that an update of REST framework does not break the pages.

The built files are in the repository and in the package. Projects that use the theme need no Node.js.
