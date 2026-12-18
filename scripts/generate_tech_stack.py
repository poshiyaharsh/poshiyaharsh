"""Generate the structured technology architecture SVG (cat ./tech-stack)."""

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


def render_tech_stack_svg(theme_name: str, animated: bool = True) -> str:
    """Render the 2x3 technology architecture grid SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    skills = load_json(CONFIG_DIR / "skills.json")["categories"]
    height = 336

    css = ""
    if animated:
        css = (
            "    @keyframes cardIn { from { opacity: 0; transform: translateY(4px); } "
            "to { opacity: 1; transform: translateY(0); } }\n"
            "    .tcard { opacity: 0; animation: cardIn 0.4s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .tcard { opacity: 1; animation: none; transform: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Technology Architecture — {profile['display_name']}",
            "Organized technology stack across Frontend, Backend, Databases, AI, Dev Tools, and Infrastructure.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} cat ./tech-stack"),
    ]

    cols = 2
    card_w = 414
    card_h = 84
    gap_x = 16
    gap_y = 14
    start_x = 28
    start_y = 52

    for idx, cat in enumerate(skills[:6]):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * (card_w + gap_x)
        cy = start_y + r * (card_h + gap_y)
        accent = palette["accent_emerald"] if cat.get("accent") == "emerald" else palette["accent_cyan"]
        delay = 0.08 * idx
        g_attr = f' class="tcard" style="animation-delay: {delay:.2f}s"' if animated else ""

        items = cat["items"]
        line1 = "  •  ".join(items[:4])
        line2 = "  •  ".join(items[4:])

        parts.append(f"  <g{g_attr}>\n")
        parts.append(
            f'    <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="8" '
            f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
            f'    <rect x="{cx}" y="{cy + 14}" width="3" height="16" rx="1.5" fill="{accent}"/>\n'
            f'    <text x="{cx + 16}" y="{cy + 27}" class="mono" font-size="12.5" font-weight="700" '
            f'fill="{accent}">{esc(cat["name"].upper())}</text>\n'
            f'    <text x="{cx + 16}" y="{cy + 50}" class="mono" font-size="11.5" '
            f'fill="{palette["text_primary"]}">{esc(line1)}</text>\n'
        )
        if line2:
            parts.append(
                f'    <text x="{cx + 16}" y="{cy + 69}" class="mono" font-size="11.5" '
                f'fill="{palette["text_secondary"]}">{esc(line2)}</text>\n'
            )
        parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_tech_stack(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate tech-stack SVGs for requested themes."""
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "tech-stack.svg"
        atomic_write_text(out, render_tech_stack_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"tech-stack-{theme}.svg"
            atomic_write_text(static_out, render_tech_stack_svg(theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_tech_stack()
