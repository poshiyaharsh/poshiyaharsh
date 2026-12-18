"""Generate the whoami developer identity SVG (with ASCII portrait when available)."""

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
)

DEFAULT_MONOGRAM_ART = [
    "  ██╗  ██╗ █████╗ ██████╗ ███████╗██╗  ██╗",
    "  ██║  ██║██╔══██╗██╔══██╗██╔════╝██║  ██║",
    "  ███████║███████║██████╔╝███████╗███████║",
    "  ██╔══██║██╔══██║██╔══██╗╚════██║██╔══██║",
    "  ██║  ██║██║  ██║██║  ██║███████║██║  ██║",
    "  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝",
    "                                          ",
    "  [ PORTRAIT PIPELINE: STANDBY ]          ",
    "  Provide local photo to render ASCII     ",
]


def render_identity_svg(theme_name: str, animated: bool = True) -> str:
    """Render the combined whoami identity + ASCII panel SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    portrait_file = DATA_DIR / "portrait_ascii.json"

    has_portrait = portrait_file.exists()
    if has_portrait:
        ascii_data = load_json(portrait_file)
        all_lines = ascii_data.get("lines", [])
        cols = max((len(l) for l in all_lines), default=68)
        if cols >= 90:
            ascii_lines = all_lines[:56]
            ascii_font_size = 3.9
            ascii_line_h = 5.1
        else:
            ascii_lines = all_lines[:44]
            ascii_font_size = 5.4
            ascii_line_h = 6.8
        height = max(330, 86 + int(len(ascii_lines) * ascii_line_h))
    else:
        ascii_lines = DEFAULT_MONOGRAM_ART
        height = 310
        ascii_font_size = 10.5
        ascii_line_h = 16.0

    css = ""
    if animated:
        css = (
            "    @keyframes lineReveal { from { opacity: 0; } to { opacity: 1; } }\n"
            "    .lrow { opacity: 0; animation: lineReveal 0.3s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .lrow { opacity: 1; animation: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Developer Identity — {profile['display_name']}",
            f"Neofetch-style profile for {profile['display_name']} ({profile['role']}).",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} whoami"),
    ]

    # Left panel: ASCII portrait or monogram box
    left_x, left_y, left_w, left_h = 28, 52, 360, height - 74
    parts.append(
        f'  <rect x="{left_x}" y="{left_y}" width="{left_w}" height="{left_h}" rx="8" '
        f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
    )

    art_start_y = left_y + (26 if has_portrait else 48)
    for idx, line in enumerate(ascii_lines):
        ly = art_start_y + idx * ascii_line_h
        delay = min(2.5, 0.05 * idx)
        anim = f' class="mono lrow" style="animation-delay: {delay:.2f}s"' if animated else ' class="mono"'
        color = palette["accent_emerald"] if (not has_portrait and idx < 6) else palette["text_primary"]
        if not has_portrait and idx >= 7:
            color = palette["accent_cyan"] if idx == 7 else palette["text_secondary"]
        parts.append(
            f'  <text x="{left_x + 18}" y="{ly:.1f}"{anim} font-size="{ascii_font_size}" '
            f'xml:space="preserve" fill="{color}">{esc(line)}</text>\n'
        )

    # Right panel: Neofetch specs
    right_x = 408
    right_w = width - right_x - 28
    parts.append(
        f'  <rect x="{right_x}" y="52" width="{right_w}" height="{left_h}" rx="8" '
        f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
        f'  <text x="{right_x + 20}" y="82" class="mono" font-size="14" font-weight="700" '
        f'fill="{palette["accent_emerald"]}">{esc(profile["username"])}@harsh.dev</text>\n'
        f'  <line x1="{right_x + 20}" y1="94" x2="{right_x + right_w - 20}" y2="94" stroke="{palette["border"]}"/>\n'
    )

    specs = [
        ("Name", profile["display_name"], palette["text_primary"]),
        ("Role", profile["role"], palette["accent_cyan"]),
        ("Education", profile["education"], palette["text_primary"]),
        ("Focus", profile["focus"], palette["text_primary"]),
        ("Frontend", "React.js / TypeScript / Tailwind", palette["text_primary"]),
        ("Backend", "Python / Node.js / ASP.NET Core", palette["text_primary"]),
        ("AI & Data", "Ollama / Local LLMs / Agentic AI", palette["text_primary"]),
        ("Award", "Cybershadez 2026 (2nd Prize)", palette["accent_emerald"]),
        ("Status", profile["availability_detail"][:38], palette["accent_emerald"]),
    ]

    for idx, (key, val, val_color) in enumerate(specs):
        sy = 118 + idx * 21
        delay = 0.08 * idx
        anim = f' class="mono lrow" style="animation-delay: {delay:.2f}s"' if animated else ' class="mono"'
        parts.append(
            f'  <text x="{right_x + 20}" y="{sy}"{anim} font-size="12" font-weight="600" '
            f'fill="{palette["accent_emerald"]}">{esc(key.ljust(10))}</text>\n'
            f'  <text x="{right_x + 112}" y="{sy}"{anim} font-size="12" '
            f'fill="{palette["text_secondary"]}">:</text>\n'
            f'  <text x="{right_x + 128}" y="{sy}"{anim} font-size="12" '
            f'fill="{val_color}">{esc(val)}</text>\n'
        )

    parts.append("</svg>\n")
    return "".join(parts)


def build_identity(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate identity SVGs for requested themes."""
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "identity.svg"
        atomic_write_text(out, render_identity_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"identity-{theme}.svg"
            atomic_write_text(static_out, render_identity_svg(theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_identity()
