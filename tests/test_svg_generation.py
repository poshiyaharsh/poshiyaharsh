"""Tests for SVG generation, XML validity, and security rules."""

import xml.etree.ElementTree as ET

from generate_achievements import render_achievements_svg
from generate_footer import render_footer_svg
from generate_header import render_header_svg
from generate_identity import render_identity_svg
from generate_tech_stack import render_tech_stack_svg
from render_heatmap import build_calendar_grid, render_heatmap_svg
from validate_profile import UNSAFE_SVG_PATTERNS


def _assert_valid_safe_svg(svg_text: str) -> None:
    root = ET.fromstring(svg_text)
    assert root.tag.endswith("svg")
    sanitized = svg_text.replace('xmlns="http://www.w3.org/2000/svg"', "")
    for pat in UNSAFE_SVG_PATTERNS:
        assert not pat.search(sanitized), f"Forbidden pattern {pat.pattern} found in SVG"


def test_all_core_svgs_valid_dark_and_light() -> None:
    sample_contrib = {
        "synced_at": "2026-12-18T06:17:00Z",
        "metrics": {
            "total_contributions": 12,
            "active_days": 4,
            "current_streak": 2,
            "longest_streak": 2,
            "busiest_day": {"date": "2026-12-17", "count": 5},
        },
        "days": [
            {"date": "2026-12-15", "level": 0, "count": 0},
            {"date": "2026-12-16", "level": 2, "count": 3},
            {"date": "2026-12-17", "level": 4, "count": 5},
            {"date": "2026-12-18", "level": 2, "count": 4},
        ],
    }
    for theme in ("dark", "light"):
        for animated in (True, False):
            _assert_valid_safe_svg(render_header_svg(theme, animated=animated))
            _assert_valid_safe_svg(render_heatmap_svg(sample_contrib, theme, animated=animated))
            _assert_valid_safe_svg(render_identity_svg(theme, animated=animated))
            _assert_valid_safe_svg(render_tech_stack_svg(theme, animated=animated))
            _assert_valid_safe_svg(render_achievements_svg(theme, animated=animated))
            _assert_valid_safe_svg(render_footer_svg(theme, animated=animated))


def test_calendar_grid_dynamic_weeks() -> None:
    days = [
        {"date": "2026-01-01", "level": 1, "count": 1},
        {"date": "2026-01-15", "level": 2, "count": 3},
    ]
    weeks, month_labels = build_calendar_grid(days)
    assert len(weeks) == 3
    assert any(m == "Jan" for _, m in month_labels)
