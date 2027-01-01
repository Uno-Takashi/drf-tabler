# Development

You need [uv](https://docs.astral.sh/uv/), and Node.js for the stylesheets. The Dev Container has both.

```bash
uv sync
uv run python example/manage.py demo        # fills the example with books
uv run python example/manage.py runserver   # http://localhost:8000
```

## Tests

```bash
uv run pytest --ignore=tests/e2e                 # without a browser
uv run playwright install chromium
npm --prefix frontend ci                         # for the comparison with Tabler
uv run pytest tests/e2e                          # E2E_BROWSER=firefox or webkit for the others
uv run nox                                       # all versions of Python and Django, and the built package
uv run nox -s releases                           # older releases of REST framework
```

| Tests | |
|---|---|
| `tests/unit` | Options, checks and template tags |
| `tests/integration` | The HTML of every page is that of REST framework, own templates, and a rule for every class name |
| `tests/e2e/test_states.py` | Every page in light and dark, on a computer and a phone: text has enough contrast ([axe](https://github.com/dequelabs/axe-core)), the same texts can be seen as without the theme, and no window is too narrow |
| `tests/e2e/test_looks.py` | The focus, links and buttons under the mouse, the options for the look |
| `tests/e2e/test_fidelity.py` | Each part against the stylesheet of Tabler (`frontend/samples.json`) |
| `tests/e2e/test_use.py` | Adding, changing and deleting; menus, tabs and boxes |

`example/states.py` has the pages: one line for each state, such as `login-error`. Tests, pictures and the preview
all use it.

The jobs of CI run in the Dev Container with [act](https://github.com/nektos/act). Run them before a pull request:

```bash
bash scripts/act.sh                                 # all jobs
bash scripts/act.sh -j tests --matrix django:5.2    # one of them
```

## Stylesheets

Sources are in `frontend/src`. After a change:

```bash
npm --prefix frontend ci
npm --prefix frontend run build
```

Commit the built files. CI compares them with a fresh build.

## Pictures

```bash
uv run python scripts/screenshot.py artifacts/light
uv run python scripts/screenshot.py artifacts/phone --only login,detail --scheme dark --width 375
uv run python scripts/build_preview.py build/preview     # all pages as static files
```

CI publishes the preview of `main` on [GitHub Pages](https://uno-takashi.github.io/drf-tabler/).

## Architecture

```text
src/drf_tabler/
  kit.py            what is particular to Tabler: its options and the stylesheet
  conf.py           the setting DRF_TABLER
  checks.py         mistakes that `manage.py check` finds
  templatetags/     the options for the templates
  templates/        see "How it works"
  static/           built by frontend/build.mjs
frontend/
  names.mjs         the names for the two markups of REST framework
  graft.mjs         moves the rules of a library to these names
  kit.mjs           which part of Tabler goes where
  src/              frame.css, fit.css and theme.css, see "How it works"
```

## Changes

Specifications are in `specs/`, written with [Spec Kit](https://github.com/github/spec-kit). Every change is a small pull
request with its reasons in the description and an entry under `## Unreleased` in `CHANGELOG.md`. A new option needs a
test and a line in these documents.

## A release

`.github/workflows/release.yml` publishes to PyPI with [trusted
publishing](https://docs.pypi.org/trusted-publishers/), so there is no token to keep. PyPI has to know the workflow
once: under [*Publishing*](https://pypi.org/manage/account/publishing/), add a pending publisher with the project and
repository `drf-tabler`, the owner `Uno-Takashi`, the workflow `release.yml` and the environment `pypi`.

1. Every pull request adds what users notice to `CHANGELOG.md`, under `## Unreleased`. This becomes the notes of the
   release.
2. When CI on `main` has passed, open *Actions*, *Release*, *Run workflow* on GitHub and choose `patch`, `minor` or
   `major`. From a terminal: `gh workflow run release.yml -f bump=minor -f target=PyPI`. With the target `nowhere` it
   only builds and checks.

The workflow writes the version, dates the changelog, builds the package and tries it in an empty project. Then it
commits and tags the version on `main`, uploads the files and publishes the release on GitHub. Up to the commit nothing
has changed, so a run that stops there can be started again. After it, use *Re-run failed jobs*.

## A new version of REST framework or Tabler

1. `uv lock --upgrade && uv sync`, or a new version in `frontend/package.json` and `npm run build`.
2. Run all tests. They fail for a class name without a rule, and for a part that no longer looks like Tabler. The build
   fails when a name in the map is gone from Tabler.
3. Take pictures before and after, and look at them.

To try a version of REST framework that is not released:

```bash
uv run --with "djangorestframework @ git+https://github.com/encode/django-rest-framework" pytest
```

At the beginning of 2027 the main branch reports an error of its own for the button with the formats, because its script
binds two tooltips or menus to it. The tests that open this menu fail there, with and without the theme.
