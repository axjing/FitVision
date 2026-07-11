"""Template loader for action templates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from algo.config import TEMPLATES_DIR


def load_template(
    action_name: str,
    template_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Load a single action template by name.

    Args:
        action_name: e.g., "squat", "pushup".
        template_dir: Override template directory.

    Returns:
        Template dict or None if not found.
    """
    d = template_dir or TEMPLATES_DIR
    path = d / f"{action_name}.json"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)  # type: ignore[no-any-return]


def load_all_templates(template_dir: Path | None = None) -> dict[str, dict[str, Any]]:
    """Load all action templates.

    Returns:
        Dict mapping action_name to template dict.
    """
    d = template_dir or TEMPLATES_DIR
    templates: dict[str, dict[str, Any]] = {}
    for path in sorted(d.glob("*.json")):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
            templates[data["action_name"]] = data
    return templates


def load_template_as_dataclass(action_name: str) -> Any | None:
    """Load a template and return it as a simple data object."""
    raw = load_template(action_name)
    if raw is None:
        return None

    from dataclasses import dataclass

    @dataclass
    class ActionTemplate:
        action_name: str
        display_name: str
        action_type: str
        primary_joints: list[str]
        counting: dict[str, Any]
        quality_ranges: dict[str, list[float]]
        score_weights: dict[str, float]
        calorie_per_min: float

    return ActionTemplate(
        action_name=raw["action_name"],
        display_name=raw["display_name"],
        action_type=raw["action_type"],
        primary_joints=raw.get("primary_joints", []),
        counting=raw.get("counting", {}),
        quality_ranges={k: list(v) for k, v in raw.get("quality_ranges", {}).items()},
        score_weights=raw.get("score_weights", {}),
        calorie_per_min=raw.get("calorie_per_min", 5.0),
    )
