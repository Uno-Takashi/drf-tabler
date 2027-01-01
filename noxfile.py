"""The version matrix. `uv run nox` runs everything except the browsers; `uv run nox -t django-6.1` runs one Django."""

import json
import os
import shutil
from pathlib import Path

import nox

nox.options.default_venv_backend = "uv"
nox.options.sessions = ["lint", "tests", "releases", "lowest", "package"]

# Every combination that the Django release itself supports.
MATRIX = [
    ("5.2", "3.10"),
    ("5.2", "3.11"),
    ("5.2", "3.12"),
    ("5.2", "3.13"),
    ("5.2", "3.14"),
    ("6.0", "3.12"),
    ("6.0", "3.13"),
    ("6.0", "3.14"),
    ("6.1", "3.12"),
    ("6.1", "3.13"),
    ("6.1", "3.14"),
    ("6.1", "3.15"),
    ("5.2", "pypy3.11"),
]


# The oldest supported release of djangorestframework and later ones, each with a Django and a Python
RELEASES = [
    ("3.15", "5.2", "3.10"),
    ("3.16", "5.2", "3.13"),
    ("3.17", "6.0", "3.14"),
]


def install(session: nox.Session, *groups: str, django: str, release: str = "") -> None:
    """The built package, and the groups of `pyproject.toml`. Without `release`: the newest djangorestframework."""
    project = nox.project.load_toml("pyproject.toml")
    pins = [f"django~={django}.0", *([f"djangorestframework~={release}.0"] if release else [])]
    session.install(*pins, *nox.project.dependency_groups(project, *groups))
    session.install("--reinstall-package", project["project"]["name"], ".")


@nox.session
@nox.parametrize(
    ("django", "python"),
    [nox.param(d, p, id=f"django={d}, python={p}", tags=["pypy" if "pypy" in p else f"django-{d}"]) for d, p in MATRIX],
)
def tests(session: nox.Session, django: str) -> None:
    install(session, "test", django=django)
    cov = [] if "pypy" in str(session.python) else ["--cov", "--cov-report="]
    session.run(
        *("pytest", "tests", "--ignore=tests/e2e", *cov, *session.posargs),
        env={"COVERAGE_FILE": f".coverage.{django}-{session.python}"},
    )


@nox.session
@nox.parametrize(("release", "django", "python"), [nox.param(*pair, id=pair[0]) for pair in RELEASES])
def releases(session: nox.Session, release: str, django: str) -> None:
    """Older releases of djangorestframework."""
    install(session, "test", django=django, release=release)
    session.run("pytest", "tests", "--ignore=tests/e2e", *session.posargs)


@nox.session(python="3.10")
def lowest(session: nox.Session) -> None:
    """The oldest versions that `pyproject.toml` allows."""
    project = nox.project.load_toml("pyproject.toml")
    session.install("--resolution=lowest-direct", "--reinstall-package", project["project"]["name"], ".")
    session.install(*nox.project.dependency_groups(project, "test"))
    session.run("pytest", "tests", "--ignore=tests/e2e", *session.posargs)


@nox.session(python="3.14")
def coverage(session: nox.Session) -> None:
    """One report of all the versions that `tests` has run on, in `build/coverage`."""
    folder = Path("build/coverage")
    session.install("coverage>=7.10")
    session.run("coverage", "combine", "--keep")
    session.run("coverage", "html", "--quiet", "--directory", str(folder))
    total = session.run("coverage", "report", "--format=total", silent=True).strip()
    badge = {"schemaVersion": 1, "label": "coverage", "message": f"{total}%", "color": "brightgreen"}
    (folder / "badge.json").write_text(json.dumps(badge), encoding="utf-8")
    session.run("coverage", "report", "--fail-under=95")


@nox.session(python="3.14")
@nox.parametrize(
    ("versions", "browser"),
    [("oldest", "chromium"), ("newest", "chromium"), ("newest", "firefox"), ("newest", "webkit")],
)
def e2e(session: nox.Session, versions: str, browser: str) -> None:
    """The engines of Chrome, Firefox and Safari. `versions`: of Django and djangorestframework."""
    oldest, newest = (RELEASES[0][1], RELEASES[0][0]), (MATRIX[-2][0], "")
    django, release = oldest if versions == "oldest" else newest
    install(session, "test", "e2e", django=django, release=release)
    session.run("playwright", "install", *(["--with-deps"] if "CI" in os.environ else []), "--only-shell", browser)
    workers = ["-n", "auto", "--maxprocesses", "4", "--dist", "load"]
    session.run("pytest", "tests/e2e", *workers, *session.posargs, env={"E2E_BROWSER": browser})


@nox.session(python="3.14")
@nox.parametrize("django", ["5.2", "6.0", "6.1"])
def package(session: nox.Session, django: str) -> None:
    """The wheel in an empty project with production settings. Argument: a wheel that is already built."""
    folder = Path(session.create_tmp())
    for old in ("dist", "project"):
        shutil.rmtree(folder / old, ignore_errors=True)
    if session.posargs:
        [wheel] = session.posargs
    else:
        session.run("uv", "build", "--quiet", "--out-dir", str(folder / "dist"), external=True)
        [wheel] = map(str, (folder / "dist").glob("*.whl"))
    session.install(f"django~={django}.0", wheel)
    script = Path("scripts/check_package.py").resolve()
    project = folder / "project"
    project.mkdir()
    session.run("python", str(script), str(project))


@nox.session(venv_backend="none")
def lint(session: nox.Session) -> None:
    """With the version of ruff in `uv.lock`, as in CI."""
    session.run("ruff", "check", ".")
    session.run("ruff", "format", "--check", ".")
