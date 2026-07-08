"""Action template management routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from algo.templates.loader import load_all_templates, load_template

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("", response_model=list[dict[str, Any]])
def list_templates() -> list[dict[str, Any]]:
    templates = load_all_templates()
    return list(templates.values())


@router.get("/{action_name}")
def get_template(action_name: str) -> dict[str, Any]:
    template = load_template(action_name)
    if template is None:
        raise HTTPException(status_code=404, detail=f"Template not found: {action_name}")
    return template
