"""The parts of the page have the look of Tabler: against its own stylesheet, with the markup of its documentation."""

import json
import os
from pathlib import Path

import pytest

FRONTEND = Path(__file__).parents[2] / "frontend"
SAMPLES = json.loads((FRONTEND / "samples.json").read_text("utf-8"))
NAMES = ["color", "backgroundColor", "borderTopColor", "borderTopWidth", "borderTopLeftRadius"]
NAMES += ["fontSize", "fontWeight", "paddingLeft"]
LOOK = f"(element) => Object.fromEntries({json.dumps(NAMES)}.map((name) => [name, getComputedStyle(element)[name]]))"


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", SAMPLES["samples"])
def test_a_part(name, scheme, show, new_page):
    stylesheet = FRONTEND / "node_modules" / SAMPLES["stylesheet"]
    if not stylesheet.exists() and "CI" not in os.environ:
        pytest.skip("npm --prefix frontend ci")
    sample = SAMPLES["samples"][name]
    options = {"color_scheme": scheme, "reduced_motion": "reduce"}
    ours, theirs = new_page(**options), new_page(**options)
    show(ours, sample["state"])
    root, body = SAMPLES["root"][scheme], SAMPLES.get("body", {}).get(scheme, "")
    head = f"<style>{stylesheet.read_text('utf-8')}</style>"
    theirs.set_content(f"<!DOCTYPE html><html {root}><head>{head}</head><body {body}>{sample['html']}</body></html>")

    expected = theirs.locator("[data-sample]").evaluate(LOOK)
    found = ours.locator(sample["ours"]).first.evaluate(LOOK)
    for other in sample.get("different", {}).get(scheme, []):
        assert expected.pop(other) != found.pop(other), f"{other} is no longer different"
    assert found == expected
