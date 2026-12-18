"""Automated profile health checks for stale data and live links (M14)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from svg_utils import CONFIG_DIR, DATA_DIR, load_json


def check_data_freshness(max_age_hours: int = 48) -> list[str]:
    """Warn if contributions.json is older than max_age_hours."""
    warnings: list[str] = []
    c_path = DATA_DIR / "contributions.json"
    if not c_path.exists():
        return ["data/contributions.json is missing"]
    data = load_json(c_path)
    synced = data.get("synced_at")
    if not synced:
        return ["data/contributions.json missing synced_at timestamp"]
    dt = datetime.fromisoformat(synced.replace("Z", "+00:00"))
    age_h = (datetime.now(timezone.utc) - dt).total_seconds() / 3600.0
    if age_h > max_age_hours:
        warnings.append(f"contributions.json is {age_h:.1f}h old (threshold {max_age_hours}h)")
    return warnings


def check_live_urls() -> list[str]:
    """Verify configured portfolio and live demo URLs return < 400."""
    warnings: list[str] = []
    profile = load_json(CONFIG_DIR / "profile.json")
    projects = load_json(CONFIG_DIR / "projects.json")["featured"]
    urls = [profile["links"]["portfolio"]] + [p["live_url"] for p in projects if p.get("live_url")]

    for url in urls:
        try:
            resp = requests.head(url, allow_redirects=True, timeout=10)
            if resp.status_code >= 400:
                warnings.append(f"URL returned HTTP {resp.status_code}: {url}")
        except Exception as exc:
            warnings.append(f"URL unreachable ({exc}): {url}")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Run HARSH.DEV profile health checks.")
    parser.add_argument("--offline", action="store_true", help="Skip network URL checks")
    args = parser.parse_args()

    issues = check_data_freshness()
    if not args.offline:
        issues.extend(check_live_urls())

    if issues:
        for w in issues:
            print(f"HEALTH WARNING: {w}")
    else:
        print("All profile health checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
