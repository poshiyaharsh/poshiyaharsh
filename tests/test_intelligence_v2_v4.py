"""Tests for V2.0-V4.0 intelligence modules, activity summarizer, and WCAG contrast."""

import xml.etree.ElementTree as ET

from fetch_activity import summarize_events
from generate_activity import render_activity_svg
from generate_ai_showcase import render_ai_showcase_svg
from generate_annual_report import render_annual_report_svg
from generate_ecosystem import render_ecosystem_svg
from generate_project_architectures import render_project_architectures_svg
from validate_profile import validate_theme_contrast


def test_summarize_events_filters_and_deduplicates() -> None:
    raw = [
        {"public": False, "type": "PushEvent", "repo": {"name": "u/secret"}, "created_at": "2026-12-01T00:00:00Z"},
        {
            "public": True,
            "type": "PushEvent",
            "repo": {"name": "poshiyaharsh/Moonshine-Money"},
            "created_at": "2026-12-03T10:00:00Z",
            "payload": {"commits": [{"sha": "abc"}]},
        },
        {
            "public": True,
            "type": "PushEvent",
            "repo": {"name": "poshiyaharsh/Moonshine-Money"},
            "created_at": "2026-12-03T12:00:00Z",
            "payload": {"commits": [{"sha": "def"}]},
        },
    ]
    items = summarize_events(raw)
    assert len(items) == 1
    assert items[0]["tag"] == "PUSH"
    assert items[0]["repo"] == "poshiyaharsh/Moonshine-Money"


def test_v2_v4_svgs_valid_xml() -> None:
    act = {"events": [{"date": "2026-12-03", "tag": "PUSH", "repo": "poshiyaharsh/Moonshine-Money", "action": "Pushed 1 commit"}]}
    contrib = {"start_date": "2025-12-18", "end_date": "2026-12-18", "metrics": {"total_contributions": 10, "active_days": 3, "longest_streak": 2, "monthly": [{"month": "2026-12", "contributions": 10, "active_days": 3}]}}
    repos = {"repositories": [{"name": "KRISHISETU-AI", "archived": False}]}
    for theme in ("dark", "light"):
        for svg in (
            render_activity_svg(act, theme),
            render_ecosystem_svg(theme),
            render_ai_showcase_svg(theme),
            render_project_architectures_svg(theme),
            render_annual_report_svg(contrib, repos, theme),
        ):
            root = ET.fromstring(svg)
            assert root.tag.endswith("svg")


def test_wcag_contrast_passes() -> None:
    assert validate_theme_contrast() == []
