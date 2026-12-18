"""Tests for GitHub contribution parsing and streak calculations."""

from datetime import date
from pathlib import Path

from fetch_contributions import compute_metrics, parse_contributions_html

FIXTURE = Path(__file__).parent / "fixtures" / "sample_contributions.html"


def test_parse_sample_contributions_html() -> None:
    html = FIXTURE.read_text(encoding="utf-8")
    parsed = parse_contributions_html(html, today=date(2026, 1, 4))
    m = parsed["metrics"]
    assert len(parsed["days"]) == 6
    assert m["total_contributions"] == 18
    assert m["active_days"] == 5
    assert m["current_streak"] == 3
    assert m["longest_streak"] == 3
    assert m["busiest_day"] == {"date": "2026-01-03", "count": 8}
    assert m["counts_complete"] is True


def test_streak_allows_yesterday_anchor() -> None:
    days = [
        {"date": "2026-02-27", "level": 1, "count": 2},
        {"date": "2026-02-28", "level": 2, "count": 4},
        {"date": "2026-03-01", "level": 0, "count": 0},
    ]
    m = compute_metrics(days, ref_today=date(2026, 3, 1), counts_complete=True)
    assert m["current_streak"] == 2
    assert m["longest_streak"] == 2


def test_missing_tooltip_does_not_fabricate_counts() -> None:
    html = """
    <div class="ContributionCalendar-day" data-date="2026-05-01" data-level="3"></div>
    <div class="ContributionCalendar-day" data-date="2026-05-02" data-level="0"></div>
    """
    parsed = parse_contributions_html(html, today=date(2026, 5, 2))
    assert parsed["metrics"]["counts_complete"] is False
    assert parsed["metrics"]["busiest_day"] is None
    assert parsed["metrics"]["active_days"] == 1
