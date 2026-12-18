"""Fetch public GitHub repository metadata without overwriting curated project copy."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from svg_utils import CONFIG_DIR, DATA_DIR, atomic_write_json, load_json

GITHUB_API_REPOS = "https://api.github.com/users/{username}/repos?per_page=100&sort=updated"


def fetch_public_repos(username: str, timeout: int = 15) -> list[dict[str, Any]]:
    """Fetch public non-private repository metadata from GitHub REST API."""
    headers = {
        "User-Agent": "HARSH.DEV-Profile-Sync/1.0",
        "Accept": "application/vnd.github+json",
    }
    resp = requests.get(GITHUB_API_REPOS.format(username=username), headers=headers, timeout=timeout)
    resp.raise_for_status()
    raw = resp.json()
    if not isinstance(raw, list):
        raise ValueError("Unexpected GitHub API response format")

    cleaned: list[dict[str, Any]] = []
    for repo in raw:
        if repo.get("private"):
            continue
        cleaned.append(
            {
                "name": repo["name"],
                "description": repo.get("description") or "",
                "language": repo.get("language") or "",
                "topics": repo.get("topics") or [],
                "stars": int(repo.get("stargazers_count") or 0),
                "forks": int(repo.get("forks_count") or 0),
                "archived": bool(repo.get("archived")),
                "url": repo.get("html_url") or "",
                "homepage": repo.get("homepage") or "",
                "updated_at": repo.get("updated_at") or "",
            }
        )
    return cleaned


def sync_repositories(username: str | None = None, output_path: Path | None = None) -> dict[str, Any]:
    """Fetch public repos and save validated metadata to data/repositories.json."""
    profile = load_json(CONFIG_DIR / "profile.json")
    user = username or profile["username"]
    target = output_path or (DATA_DIR / "repositories.json")

    repos = fetch_public_repos(user)
    payload = {
        "username": user,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(repos),
        "repositories": repos,
    }
    atomic_write_json(target, payload)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public GitHub repository metadata.")
    parser.add_argument("--username", help="GitHub username override")
    parser.add_argument("--output", type=Path, help="Output JSON path")
    args = parser.parse_args()
    data = sync_repositories(username=args.username, output_path=args.output)
    print(f"Synced {data['count']} public repositories for {data['username']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
