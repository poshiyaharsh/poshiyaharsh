"""Generate the developer achievements timeline SVG (cat ./achievements.log)."""

from __future__ import annotations

from pathlib import Path

from svg_utils import (
    CONFIG_DIR,
    GENERATED_DIR,
    atomic_write_text,
    esc,
    get_theme,
    load_json,
    svg_header,
    terminal_frame,
)


def render_achievements_svg(theme_name: str, animated: bool = True) -> str:
    """Render the minimal achievements.log timeline SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    entries = load_json(CONFIG_DIR / "achievements.json")["entries"]
    height = 76 + len(entries) * 48

    css = ""
    if animated:
        css = (
            "    @keyframes logIn { from { opacity: 0; transform: translateX(-4px); } "
            "to { opacity: 1; transform: translateX(0); } }\n"
            "    .litem { opacity: 0; animation: logIn 0.35s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .litem { opacity: 1; animation: none; transform: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Achievements — {profile['display_name']}",
            "Verified timeline of awards, education, internships, and certifications.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} cat ./achievements.log"),
        f'  <line x1="126" y1="62" x2="126" y2="{height - 26}" stroke="{palette["border"]}" stroke-width="1.5"/>\n',
    ]

    for idx, item in enumerate(entries):
        y = 74 + idx * 46
        delay = 0.08 * idx
        g_attr = f' class="litem" style="animation-delay: {delay:.2f}s"' if animated else ""
        tag = item["tag"]
        dot_color = palette["accent_emerald"] if tag in {"AWARD", "EXP"} else palette["accent_cyan"]

        parts.append(f"  <g{g_attr}>\n")
        parts.append(
            f'    <text x="112" y="{y}" text-anchor="end" class="mono" font-size="11.5" '
            f'font-weight="600" fill="{palette["text_secondary"]}">{esc(item["date"])}</text>\n'
            f'    <circle cx="126" cy="{y - 4}" r="4.5" fill="{palette["bg_primary"]}" '
            f'stroke="{dot_color}" stroke-width="2"/>\n'
            f'    <rect x="146" y="{y - 15}" width="54" height="18" rx="4" '
            f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
            f'    <text x="173" y="{y - 2}" text-anchor="middle" class="mono" font-size="10" '
            f'font-weight="700" fill="{dot_color}">{esc(tag)}</text>\n'
            f'    <text x="212" y="{y - 2}" class="mono" font-size="12.5" font-weight="700" '
            f'fill="{palette["text_primary"]}">{esc(item["title"])}</text>\n'
            f'    <text x="212" y="{y + 15}" class="mono" font-size="11" '
            f'fill="{palette["text_secondary"]}">{esc(item["detail"])}</text>\n'
        )
        parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_achievements(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate achievement timeline SVGs."""
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "achievements.svg"
        atomic_write_text(out, render_achievements_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"achievements-{theme}.svg"
            atomic_write_text(static_out, render_achievements_svg(theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_achievements()
