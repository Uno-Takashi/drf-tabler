# drf-tabler Constitution

## Core Principles

### I. The Library's Own Rules

The build takes the rules of Tabler from its npm package and moves them to the class names of REST framework. Nobody copies
values by hand or draws something that only looks alike.

### II. The HTML Stays That of REST Framework

Templates extend their namesakes and change the head and the name of the site only. Own templates of a project, scripts and
answers in other formats stay as they are.

### III. Nothing to Run

The theme adds no JavaScript, no inline styles and no requests to other servers, and users need no Node.js.

### IV. Usable by Everyone

Text has the contrast of WCAG 2.2 AA in light and dark, focus can be seen, and pages fit a phone. Where Tabler falls short of
that, the theme departs from it as little as needed, and `docs/limits.md` says so.

### V. Proven, Not Claimed

Each part is compared with Tabler in a browser, property by property. A browser, a version of Python, Django or REST framework
is called supported only while a test runs against it.

## Technology Constraints

- Python 3.10 or later, Django 5.2 or later, Django REST framework 3.15 or later, without upper limits.
- uv, Ruff, pytest and nox; Playwright with axe in Chromium, Firefox and WebKit.
- Lightning CSS and PostCSS for the build. Built files are committed, and CI compares them with a fresh build.

## Development Workflow

- Specifications live in `specs/` (Spec Kit): specification, plan, research, tasks. GitHub Flow with small pull requests, one
  topic each, merged after CI has passed.
- Code and comments say what something is. Reasons, alternatives and history stand in the pull request and in `specs/`.
- Gates before a change is done: `uv run ruff check .`, `uv run pytest`, and for changes to a stylesheet
  `npm --prefix frontend run check`.
- Every pull request that users notice adds its entry under `## Unreleased` in `CHANGELOG.md`.

## Governance

This constitution takes precedence over other conventions in the repository. Amendments are made in this file with a version
bump (major: a principle is removed or redefined; minor: one is added; patch: wording).

**Version**: 1.0.0 | **Ratified**: 2027-01-01 | **Last Amended**: 2027-01-01
