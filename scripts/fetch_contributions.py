"""Fetch and parse public GitHub contribution calendar data for poshiyaharsh."""

from __future__ import annotations

import argparse
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

from svg_utils import CONFIG_DIR, DATA_DIR, atomic_write_json, load_json

CONTRIB_URL_TEMPLATE = "https://github.com/users/{username}/contributions"
DEFAULT_TIMEOUT = 15
MAX_RETRIES = 3


def fetch_html_with_retries(url: str, timeout: int = DEFAULT_TIMEOUT, retries: int = MAX_RETRIES) -> str:
    """Fetch HTML with exponential backoff and User-Agent header."""
    headers = {
        "User-Agent": "HARSH.DEV-Profile-Sync/1.0 (+https://github.com/poshiyaharsh)",
        "Accept": "text/html,application/xhtml+xml",
    }
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
            if "ContributionCalendar" not in resp.text and "data-date" not in resp.text:
                raise ValueError("Response HTML missing expected contribution calendar markers")
            return resp.text
        except Exception as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2**attempt)
    raise RuntimeError(f"Failed to fetch contributions from {url}: {last_err}") from last_err


def _extract_count_from_tooltip(tooltip_text: str) -> int | None:
    """Extract integer contribution count from GitHub tooltip text."""
    text = tooltip_text.strip()
    if re.search(r"\bNo\s+contributions\b", text, re.IGNORECASE):
        return 0
    match = re.search(r"(\d[\d,]*)\s+contributions?", text, re.IGNORECASE)
    if match:
        return int(match.group(1).replace(",", ""))
    return None


def parse_contributions_html(html: str, today: date | None = None) -> dict[str, Any]:
    """Parse GitHub contributions HTML into validated daily records and metrics."""
    soup = BeautifulSoup(html, "html.parser")
    ref_today = today or datetime.now(timezone.utc).date()

    # Map tooltip id -> count
    tooltip_counts: dict[str, int] = {}
    for tip in soup.find_all("tool-tip"):
        tip_for = tip.get("for")
        if tip_for:
            parsed = _extract_count_from_tooltip(tip.get_text(" ", strip=True))
            if parsed is not None:
                tooltip_counts[tip_for] = parsed

    days_by_date: dict[str, dict[str, Any]] = {}
    for cell in soup.select("[data-date]"):
        raw_date = cell.get("data-date")
        if not raw_date:
            continue
        try:
            date.fromisoformat(raw_date)
        except ValueError:
            continue

        raw_level = cell.get("data-level", "0")
        try:
            level = max(0, min(4, int(raw_level)))
        except ValueError:
            level = 0

        count: int | None = None
        cell_id = cell.get("id")
        if cell_id and cell_id in tooltip_counts:
            count = tooltip_counts[cell_id]
        elif cell.get("data-count") is not None:
            try:
                count = int(cell["data-count"])
            except ValueError:
                count = None
        elif level == 0:
            # Zero intensity reliably means 0 contributions when tooltip is absent
            count = 0

        days_by_date[raw_date] = {
            "date": raw_date,
            "level": level,
            "count": count,
        }

    if not days_by_date:
        raise ValueError("No valid contribution day cells found in HTML")

    sorted_dates = sorted(days_by_date.keys())
    days = [days_by_date[d] for d in sorted_dates]

    # Check if exact counts are available for all days
    counts_complete = all(d["count"] is not None for d in days)

    # Also check GitHub's summary heading if present (e.g. "245 contributions in the last year")
    header_total: int | None = None
    heading = soup.find("h2", id="js-contribution-activity-description") or soup.find(
        "h2", string=re.compile(r"contributions?\s+in\s+the\s+last\s+year", re.IGNORECASE)
    )
    if heading:
        m = re.search(r"([\d,]+)\s+contributions?", heading.get_text(" ", strip=True), re.IGNORECASE)
        if m:
            header_total = int(m.group(1).replace(",", ""))

    total_contributions: int | None = (
        sum(int(d["count"]) for d in days) if counts_complete else header_total
    )

    metrics = compute_metrics(days, ref_today=ref_today, counts_complete=counts_complete)
    metrics["total_contributions"] = total_contributions
    metrics["counts_complete"] = counts_complete

    return {
        "source": "github_public_contributions",
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "start_date": sorted_dates[0],
        "end_date": sorted_dates[-1],
        "metrics": metrics,
        "days": days,
    }


def _is_active(day: dict[str, Any]) -> bool:
    if day["count"] is not None:
        return int(day["count"]) > 0
    return int(day["level"]) > 0


def compute_metrics(
    days: list[dict[str, Any]],
    ref_today: date | None = None,
    counts_complete: bool = True,
) -> dict[str, Any]:
    """Compute active days, streaks, busiest day, and monthly totals from sorted days."""
    if not days:
        return {
            "active_days": 0,
            "current_streak": 0,
            "longest_streak": 0,
            "busiest_day": None,
            "monthly": [],
        }

    today = ref_today or date.fromisoformat(days[-1]["date"])
    by_date = {date.fromisoformat(d["date"]): d for d in days}
    min_d = min(by_date.keys())
    max_d = max(by_date.keys())

    active_days = sum(1 for d in days if _is_active(d))

    # Longest streak across continuous calendar days
    longest_streak = 0
    running = 0
    cursor = min_d
    while cursor <= max_d:
        entry = by_date.get(cursor)
        if entry is not None and _is_active(entry):
            running += 1
            if running > longest_streak:
                longest_streak = running
        else:
            running = 0
        cursor += timedelta(days=1)

    # Current streak: if today has activity, count back from today;
    # otherwise if yesterday has activity, count back from yesterday (standard GitHub streak rule).
    anchor = today if today in by_date and _is_active(by_date[today]) else today - timedelta(days=1)
    current_streak = 0
    cursor = anchor
    while cursor >= min_d:
        entry = by_date.get(cursor)
        if entry is not None and _is_active(entry):
            current_streak += 1
            cursor -= timedelta(days=1)
        else:
            break

    # Busiest day (only if exact counts are available)
    busiest_day: dict[str, Any] | None = None
    if counts_complete:
        best = max(days, key=lambda d: (int(d["count"] or 0), d["date"]))
        if int(best["count"] or 0) > 0:
            busiest_day = {"date": best["date"], "count": int(best["count"])}

    # Monthly aggregation
    monthly_map: dict[str, dict[str, Any]] = {}
    for d in days:
        ym = d["date"][:7]
        bucket = monthly_map.setdefault(ym, {"month": ym, "active_days": 0, "contributions": 0 if counts_complete else None})
        if _is_active(d):
            bucket["active_days"] += 1
        if counts_complete and bucket["contributions"] is not None:
            bucket["contributions"] += int(d["count"] or 0)

    return {
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "busiest_day": busiest_day,
        "monthly": [monthly_map[k] for k in sorted(monthly_map.keys())],
    }


def sync_contributions(username: str | None = None, output_path: Path | None = None) -> dict[str, Any]:
    """Fetch, parse, validate, and atomically store contribution data."""
    profile = load_json(CONFIG_DIR / "profile.json")
    user = username or profile["username"]
    target = output_path or (DATA_DIR / "contributions.json")

    html = fetch_html_with_retries(CONTRIB_URL_TEMPLATE.format(username=user))
    parsed = parse_contributions_html(html)
    parsed["username"] = user
    atomic_write_json(target, parsed)
    return parsed


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public GitHub contributions.")
    parser.add_argument("--username", help="GitHub username override")
    parser.add_argument("--output", type=Path, help="Output JSON path")
    args = parser.parse_args()
    data = sync_contributions(username=args.username, output_path=args.output)
    m = data["metrics"]
    print(
        f"Synced {len(data['days'])} days for {data['username']} | "
        f"total={m['total_contributions']} active={m['active_days']} "
        f"streak={m['current_streak']}/{m['longest_streak']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
