# Implementation Plan: Tabler theme for Django REST framework

**Branch**: `001-drf-theme` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)

## Summary

A Django app that extends three templates of REST framework, one built stylesheet, a setting and system
checks.

## Technical Context

**Language/Version**: Python 3.10 to 3.15; CSS. The build with Node.js is for developers only

**Dependencies**: Django 5.2 or later, Django REST framework 3.15 or later. Built from the npm package of
Tabler. Development: uv, nox, ruff, Playwright, axe

**Testing**: pytest with the test client of Django; Playwright in Chromium, Firefox and WebKit

**Constraints**: no Node.js for users, so the built files are committed

## Constitution Check

| Principle | How the plan meets it |
|---|---|
| The library's own rules | A build that rewrites selectors and leaves declarations alone |
| The HTML stays that of REST framework | Three templates that extend their namesakes; a test compares every body |
| Nothing to run | One stylesheet; the built files are in the package |
| Usable by everyone | Contrast on every page in light and dark, wide and narrow |
| Proven, not claimed | Each part against the stylesheet of Tabler, a matrix of versions and three browsers in CI |

## Decisions

| Decision | Reason |
|---|---|
| The HTML stays | Templates of projects build on it, and REST framework changes it often |
| Rules of Tabler on other class names | The look is that of the library and no imitation |
| Templates that extend their namesakes | Own `api.html` and `login.html` get the look without a change |
| Both markups in one stylesheet | The next version of REST framework must not break the pages |
| Cascade layers | A stylesheet of a project wins with simple selectors |
| No upper limit for versions | A theme must not keep a project from a security update |
| Django REST framework 3.15 or later | The oldest release whose pages pass all tests with Django 5.2 |
| The browser tests run on the oldest versions, too | The pages of older releases have other markup |

## Project Structure

```text
src/drf_tabler/        the package
frontend/           the build of the stylesheets
example/            an API with every page, in example/states.py
scripts/            pictures, preview, release and the check of the package
tests/              unit, integration, e2e
```
