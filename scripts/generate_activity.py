"""Render recent public development activity SVG (cat ./recent-activity.log)."""

from __future__ import annotations

from pathlib import Path

from svg_utils import (
    CONFIG_DIR,
    DATA_DIR,
    GENERATED_DIR,
    atomic_write_text,
    esc,
    get_theme,
    load_json,
    svg_header,
    terminal_frame,
    truncate_text,
)


def render_activity_svg(activity_data: dict, theme_name: str, animated: bool = True) -> str:
    """Render recent public activity stream SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    events = activity_data.get("events", [])[:6]
    height = max(140, 74 + len(events) * 32)

    css = ""
    if animated:
        css = (
            "    @keyframes actIn { from { opacity: 0; } to { opacity: 1; } }\n"
            "    .arow { opacity: 0; animation: actIn 0.35s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .arow { opacity: 1; animation: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Recent Public Activity — {profile['display_name']}",
            "Recent public GitHub pushes, creations, and repository activity.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} tail -n 6 ./public-activity.log"),
    ]

    if not events:
        parts.append(
            f'  <text x="32" y="88" class="mono" font-size="12" fill="{palette["text_secondary"]}">'
            f"No recent public events in the last 90 days.</text>\n"
        )
    else:
        for idx, ev in enumerate(events):
            y = 70 + idx * 32
            delay = 0.07 * idx
            cls = f' class="arow" style="animation-delay: {delay:.2f}s"' if animated else ""
            tag = ev["tag"]
            tag_color = palette["accent_emerald"] if tag in {"PUSH", "RELEASE", "PR"} else palette["accent_cyan"]
            repo_short = truncate_text(ev["repo"], 36)
            action_short = truncate_text(ev["action"], 30)

            parts.append(f"  <g{cls}>\n")
            parts.append(
                f'    <text x="32" y="{y}" class="mono" font-size="11" fill="{palette["text_secondary"]}">{esc(ev["date"])}</text>\n'
                f'    <rect x="118" y="{y - 12}" width="60" height="16" rx="3" fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
                f'    <text x="148" y="{y - 0.5}" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{tag_color}">{esc(tag)}</text>\n'
                f'    <text x="192" y="{y}" class="mono" font-size="11.5" font-weight="600" fill="{palette["text_primary"]}">{esc(repo_short)}</text>\n'
                f'    <text x="{width - 32}" y="{y}" text-anchor="end" class="mono" font-size="11" fill="{palette["text_secondary"]}">{esc(action_short)}</text>\n'
            )
            parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_activity(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate recent-activity SVGs from data/activity.json."""
    src = DATA_DIR / "activity.json"
    data = load_json(src) if src.exists() else {"events": []}
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "recent-activity.svg"
        atomic_write_text(out, render_activity_svg(data, theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"recent-activity-{theme}.svg"
            atomic_write_text(static_out, render_activity_svg(data, theme, animated=False))
            written.append(static_out)
    return written
