"""Tests for public repository metadata normalization."""

from unittest.mock import patch

from fetch_repositories import fetch_public_repos


def test_fetch_public_repos_filters_private() -> None:
    fake_api = [
        {
            "name": "KRISHISETU-AI",
            "private": False,
            "description": "Smart farming",
            "language": "Python",
            "topics": ["ai"],
            "stargazers_count": 2,
            "forks_count": 0,
            "archived": False,
            "html_url": "https://github.com/poshiyaharsh/KRISHISETU-AI",
            "homepage": "https://krishisetu-ai-gamma.vercel.app/",
            "updated_at": "2026-11-16T00:00:00Z",
        },
        {
            "name": "secret-repo",
            "private": True,
            "html_url": "https://github.com/poshiyaharsh/secret-repo",
        },
    ]

    class FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> list[dict]:
            return fake_api

    with patch("fetch_repositories.requests.get", return_value=FakeResp()):
        repos = fetch_public_repos("poshiyaharsh")

    assert len(repos) == 1
    assert repos[0]["name"] == "KRISHISETU-AI"
    assert repos[0]["stars"] == 2
