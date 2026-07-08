"""Tests for action templates."""

from algo.templates.loader import load_all_templates, load_template


def test_load_squat_template():
    template = load_template("squat")
    assert template is not None
    assert template["action_name"] == "squat"
    assert template["display_name"] == "深蹲"
    assert template["action_type"] == "strength"
    assert "knee" in template["quality_ranges"]


def test_load_nonexistent_template():
    assert load_template("nonexistent_action") is None


def test_load_all_templates():
    templates = load_all_templates()
    assert len(templates) == 15
    assert "squat" in templates
    assert "pushup" in templates
    assert "burpee" in templates
