"""Generate individual linked SVG project cards for featured repositories."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from svg_utils import (
    CONFIG_DIR,
    DATA_DIR,
    PROJECTS_ASSETS_DIR,
    atomic_write_text,
    esc,
    get_theme,
    load_json,
    svg_header,
    truncate_text,
)


def _repo_metadata_map() -> dict[str, dict[str, Any]]:
    repos_file = DATA_DIR / "repositories.json"
    if not repos_file.exists():
        return {}
    data = load_json(repos_file)
    return {r["name"]: r for r in data.get("repositories", [])}


def render_project_card_svg(
    project: dict[str, Any],
    repo_meta: dict[str, Any] | None,
    theme_name: str,
) -> str:
    """Render a 440x172 project card SVG."""
    palette, font_family, _ = get_theme(theme_name)
    w, h = 440, 172

    title = project["title"]
    desc = truncate_text(project["description"], 54)
    feature = truncate_text(project["feature"], 52)
    status = project.get("status", "ACTIVE")
    status_color = palette["accent_emerald"] if status == "LIVE" else palette["accent_cyan"]
    stars = int(repo_meta.get("stars", 0)) if repo_meta else 0
    meta_str = f"★ {stars}" if stars > 0 else "PUBLIC REPO"
    if project.get("live_url"):
        meta_str = f"{meta_str}  •  DEMO"

    techs = project.get("tech", [])[:3]

    parts = [
        svg_header(
            w,
            h,
            f"Project: {title}",
            project["description"],
            font_family,
        ),
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" '
        f'fill="{palette["bg_card"]}" stroke="{palette["border"]}" stroke-width="1.5"/>\n',
        f'  <rect x="0.75" y="16" width="3" height="22" rx="1.5" fill="{status_color}"/>\n',
        f'  <text x="20" y="32" class="mono" font-size="15" font-weight="700" '
        f'fill="{palette["text_primary"]}">{esc(title)}</text>\n',
        f'  <rect x="{w - 86}" y="16" width="68" height="20" rx="4" '
        f'fill="{palette["bg_secondary"]}" stroke="{palette["border"]}"/>\n',
        f'  <text x="{w - 52}" y="30" text-anchor="middle" class="mono" font-size="10" '
        f'font-weight="600" fill="{status_color}">{esc(status)}</text>\n',
        f'  <text x="20" y="60" class="mono" font-size="11.5" '
        f'fill="{palette["text_secondary"]}">{esc(desc)}</text>\n',
        f'  <text x="20" y="84" class="mono" font-size="11" '
        f'fill="{palette["accent_emerald"]}">&gt; <tspan fill="{palette["text_primary"]}">{esc(feature)}</tspan></text>\n',
    ]

    # Tech pills
    px = 20
    for tech in techs:
        tw = max(56, len(tech) * 7.5 + 18)
        parts.append(
            f'  <rect x="{px}" y="102" width="{tw:.0f}" height="22" rx="4" '
            f'fill="{palette["bg_secondary"]}" stroke="{palette["border"]}"/>\n'
            f'  <text x="{px + tw / 2:.1f}" y="117" text-anchor="middle" class="mono" '
            f'font-size="10.5" fill="{palette["accent_cyan"]}">{esc(tech)}</text>\n'
        )
        px += int(tw) + 8

    parts.append(
        f'  <line x1="20" y1="138" x2="{w - 20}" y2="138" stroke="{palette["border"]}"/>\n'
        f'  <text x="20" y="156" class="mono" font-size="10.5" '
        f'fill="{palette["text_secondary"]}">{esc(meta_str)}</text>\n'
        f'  <text x="{w - 20}" y="156" text-anchor="end" class="mono" font-size="10.5" '
        f'fill="{palette["accent_emerald"]}">View Repository →</text>\n'
        "</svg>\n"
    )
    return "".join(parts)


def build_project_cards(themes: list[str] | None = None) -> list[Path]:
    """Generate dark/light SVG cards for each configured featured project."""
    projects = load_json(CONFIG_DIR / "projects.json")["featured"]
    repo_map = _repo_metadata_map()
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        for proj in projects:
            slug = proj["slug"]
            meta = repo_map.get(proj["repo"])
            out = PROJECTS_ASSETS_DIR / f"{slug}-{theme}.svg"
            atomic_write_text(out, render_project_card_svg(proj, meta, theme))
            written.append(out)
    return written


if __name__ == "__main__":
    build_project_cards()
