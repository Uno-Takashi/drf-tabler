# Quickstart: checking the feature

Open the Dev Container, or install uv, Node.js and a browser of Playwright (`uv run playwright install --with-deps chromium`).

```bash
uv sync
npm --prefix frontend ci
uv run python example/manage.py demo
uv run python example/manage.py runserver
```

| Story | Check |
|---|---|
| 1: installing | `uv run pytest tests/integration tests/unit`, and `uv run nox -s package` |
| 2: trying an API | `uv run pytest tests/e2e`; `E2E_BROWSER=firefox` or `webkit` for the others |
| 3: the look of the project | `uv run pytest tests/unit` |
| 4: an update of REST framework | The command with `git+https://` in [development.md](../../docs/development.md) |
| All | `uv run nox` for every version, and `uv run python scripts/build_preview.py build/preview` to look at every page |
