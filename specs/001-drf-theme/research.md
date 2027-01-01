# Research: Tabler theme for Django REST framework

Read on 2027-01-01: Django REST framework 3.18.3 and its main branch, Tabler 1.8.8.

## R1. How the browsable API can be themed

REST framework documents the block `bootstrap_theme` for another theme of Bootstrap, and `api.html` for own changes. The
other stylesheets stand in the block `style`.

A template can extend another one with its own name. Django then goes on to the next app that has it.

**Decision**: `base.html`, `admin.html` and `login_base.html` extend their namesakes and replace `style` and `branding`.

**Alternative considered**: copies of the templates with the markup of Tabler. Every release of REST framework could
break them, and templates of projects that use the class names of Bootstrap would lose their look.

## R2. The class names

Version 3.18.3 has the markup of Bootstrap 3, with `btn-default`, `well` and `glyphicon`. The main branch has that of
Bootstrap 5, with `btn-outline-secondary`, `card` and SVG icons.

**Decision**: one table with the names of both, in `frontend/names.mjs`.

## R3. Size of the stylesheet

The stylesheet of Tabler is about 900 kB, because the file has all components.

**Decision**: rules for parts that REST framework does not have are dropped, and then the variables and animations that
nothing reads any more.

## R4. Dark mode without a script

Tabler writes its dark rules for the attribute `data-bs-theme` on `<html>`, which a script sets. `base.html` of REST framework writes `<html>` without a block, so a template cannot add an attribute.

**Decision**: the option stands in `<meta name="color-scheme">`. The stylesheet looks for it with `:has()`.

## R5. Contrast

Tabler has red text on a dark card with a contrast below 4.5.

**Decision**: change colours in `theme.css` where text would be hard to read, and say so in `docs/limits.md`.
