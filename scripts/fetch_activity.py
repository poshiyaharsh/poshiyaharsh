"""Fetch recent public GitHub development events for poshiyaharsh."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from svg_utils import CONFIG_DIR, DATA_DIR, atomic_write_json, load_json

EVENTS_URL = "https://api.github.com/users/{username}/events/public?per_page=40"


def summarize_events(raw_events: list[dict[str, Any]], max_items: int = 6) -> list[dict[str, Any]]:
    """Summarize public GitHub events without exposing private repositories."""
    items: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str, str]] = set()

    for ev in raw_events:
        if not ev.get("public", True):
            continue
        ev_type = ev.get("type", "")
        repo_name = (ev.get("repo") or {}).get("name", "")
        created = (ev.get("created_at") or "")[:10]
        if not repo_name or not created:
            continue

        payload = ev.get("payload") or {}
        if ev_type == "PushEvent":
            commits = payload.get("commits") or []
            n_commits = len(commits)
            action = f"Pushed {n_commits} commit{'s' if n_commits != 1 else ''}" if n_commits else "Pushed updates"
            tag = "PUSH"
        elif ev_type == "CreateEvent":
            ref_type = payload.get("ref_type") or "repository"
            action = f"Created {ref_type}"
            tag = "CREATE"
        elif ev_type == "PullRequestEvent":
            act = payload.get("action") or "updated"
            action = f"Pull request {act}"
            tag = "PR"
        elif ev_type == "ReleaseEvent":
            rel = (payload.get("release") or {}).get("tag_name") or "release"
            action = f"Published {rel}"
            tag = "RELEASE"
        elif ev_type == "WatchEvent":
            action = "Starred repository"
            tag = "STAR"
        else:
            continue

        dedup_key = (tag, repo_name, created)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        items.append({"date": created, "tag": tag, "repo": repo_name, "action": action})
        if len(items) >= max_items:
            break

    return items


def sync_activity(username: str | None = None, output_path: Path | None = None) -> dict[str, Any]:
    """Fetch public events and save summarized activity to data/activity.json."""
    profile = load_json(CONFIG_DIR / "profile.json")
    user = username or profile["username"]
    target = output_path or (DATA_DIR / "activity.json")

    headers = {"User-Agent": "HARSH.DEV-Profile-Sync/2.0", "Accept": "application/vnd.github+json"}
    resp = requests.get(EVENTS_URL.format(username=user), headers=headers, timeout=15)
    resp.raise_for_status()
    raw = resp.json()
    if not isinstance(raw, list):
        raise ValueError("Unexpected GitHub Events API response")

    payload = {
        "username": user,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "events": summarize_events(raw),
    }
    atomic_write_json(target, payload)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public GitHub activity events.")
    parser.add_argument("--username")
    args = parser.parse_args()
    data = sync_activity(username=args.username)
    print(f"Synced {len(data['events'])} public activity items for {data['username']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
