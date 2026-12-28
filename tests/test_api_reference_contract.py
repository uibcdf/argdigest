from __future__ import annotations

from pathlib import Path

import pytest

import argdigest


def _extract_autosummary_items(api_index: str) -> list[str]:
    lines = api_index.splitlines()
    inside = False
    items: list[str] = []

    for line in lines:
        if ".. autosummary::" in line:
            inside = True
            continue
        if not inside:
            continue
        if line.strip() == "```":
            break
        stripped = line.strip()
        if not stripped or stripped.startswith(":") or stripped.startswith(".."):
            continue
        items.append(stripped)

    return items


def test_api_reference_matches_public_exports():
    api_index = (Path(__file__).resolve().parents[1] / "docs/api/index.md").read_text(
        encoding="utf-8"
    )
    documented = _extract_autosummary_items(api_index)
    assert documented == list(argdigest.__all__)


def _run_guide_example(heading):
    guide = Path(__file__).resolve().parents[1] / "devguide/DEVELOPER_GUIDE.md"
    section = guide.read_text(encoding="utf-8").split(heading, 1)[1]
    example = section.split("```python\n", 1)[1].split("\n```", 1)[0]
    namespace = {"__name__": __name__}
    exec(compile(example, str(guide), "exec"), namespace)
    return namespace


def test_developer_guide_applies_mapped_rules():
    example = _run_guide_example("### 2.2 Explicit mapping")
    assert example["link"]("  id  ", " parent ") == ("ID", "parent")


def test_developer_guide_validates_the_feature_dictionary():
    pytest.importorskip("pydantic", minversion="2")
    example = _run_guide_example("## 8. Minimal Example")
    register = example["register_feature"]
    assert register({"feature_id": "A", "shape_type": "cube"}) == "A"
    with pytest.raises(ValueError, match="feature"):
        register({"shape_type": "cube"})
