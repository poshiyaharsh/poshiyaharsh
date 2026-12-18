"""Tests for configuration schemas, privacy rules, and workflow YAML validity."""

from pathlib import Path

import yaml

from svg_utils import CONFIG_DIR, ROOT_DIR, load_json


def test_required_configs_exist_and_parse() -> None:
    for name in ("profile.json", "theme.json", "skills.json", "projects.json", "achievements.json"):
        data = load_json(CONFIG_DIR / name)
        assert isinstance(data, dict)


def test_privacy_rules_enforced_in_configs() -> None:
    joined = ""
    for p in CONFIG_DIR.glob("*.json"):
        joined += p.read_text(encoding="utf-8").lower()
    for forbidden in ("examveriq", "examai", "nexora", "junagadh"):
        assert forbidden not in joined, f"Private term {forbidden!r} found in config"


def test_workflow_yamls_valid() -> None:
    wf_dir = ROOT_DIR / ".github" / "workflows"
    for wf in wf_dir.glob("*.yml"):
        parsed = yaml.safe_load(wf.read_text(encoding="utf-8"))
        assert isinstance(parsed, dict)
        assert "jobs" in parsed
