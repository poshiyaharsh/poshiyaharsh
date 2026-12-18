"""Fetch public GitHub releases for featured repositories (M10)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from svg_utils import CONFIG_DIR, DATA_DIR, atomic_write_json, load_json


def sync_releases(username: str | None = None, output_path: Path | None = None) -> dict[str, Any]:
    """Check public GitHub Releases across featured repos without fabricating releases."""
    profile = load_json(CONFIG_DIR / "profile.json")
    projects = load_json(CONFIG_DIR / "projects.json")["featured"]
    user = username or profile["username"]
    target = output_path or (DATA_DIR / "releases.json")

    headers = {"User-Agent": "HARSH.DEV-Profile-Sync/3.0", "Accept": "application/vnd.github+json"}
    releases: list[dict[str, Any]] = []

    for proj in projects:
        repo = proj["repo"]
        url = f"https://api.github.com/repos/{user}/{repo}/releases?per_page=3"
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code != 200:
                continue
            for rel in resp.json():
                if rel.get("draft"):
                    continue
                releases.append(
                    {
                        "repo": repo,
                        "tag": rel.get("tag_name") or "",
                        "name": rel.get("name") or rel.get("tag_name") or "",
                        "published_at": (rel.get("published_at") or "")[:10],
                        "url": rel.get("html_url") or "",
                    }
                )
        except Exception:
            continue

    releases.sort(key=lambda r: r.get("published_at", ""), reverse=True)
    payload = {
        "username": user,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(releases),
        "releases": releases[:6],
    }
    atomic_write_json(target, payload)
    return payload
