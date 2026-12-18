"""Generate the minimal animated terminal signature footer SVG."""

from __future__ import annotations

from pathlib import Path

from svg_utils import (
    CONFIG_DIR,
    GENERATED_DIR,
    atomic_write_text,
    esc,
    get_theme,
    load_json,
    monogram_mark,
    svg_header,
)


def render_footer_svg(theme_name: str, animated: bool = True) -> str:
    """Render the minimal terminal signature footer SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    height = 88

    css = ""
    if animated:
        css = (
            "    @keyframes cursorPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }\n"
            "    .cursor { animation: cursorPulse 1.6s ease-in-out 3; }\n"
            "    @media (prefers-reduced-motion: reduce) { .cursor { animation: none; opacity: 1; } }\n"
        )

    cursor_cls = "cursor" if animated else ""
    parts = [
        svg_header(
            width,
            height,
            f"Footer — {profile['display_name']}",
            "Build. Learn. Innovate. Repeat.",
            font_family,
            css,
        ),
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="10" '
        f'fill="{palette["bg_secondary"]}" stroke="{palette["border"]}" stroke-width="1.5"/>\n',
        monogram_mark(24, 27, palette, size=34),
        f'  <text x="72" y="36" class="mono" font-size="13" font-weight="600" '
        f'fill="{palette["accent_emerald"]}">&gt; <tspan fill="{palette["text_primary"]}">Build. Learn. Innovate. Repeat.</tspan></text>\n',
        f'  <text x="72" y="64" class="mono" font-size="12.5" '
        f'fill="{palette["accent_cyan"]}">{esc(profile["prompt"])}</text>\n',
        f'  <rect x="208" y="52" width="8" height="14" rx="1" fill="{palette["accent_emerald"]}" class="{cursor_cls}"/>\n',
        f'  <text x="{width - 28}" y="64" text-anchor="end" class="mono" font-size="11" '
        f'fill="{palette["text_secondary"]}">{esc(profile["brand"])} {esc(profile["version"])}  •  harshposhiya.tech</text>\n',
        "</svg>\n",
    ]
    return "".join(parts)


def build_footer(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate footer SVGs for requested themes."""
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "footer.svg"
        atomic_write_text(out, render_footer_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"footer-{theme}.svg"
            atomic_write_text(static_out, render_footer_svg(theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_footer()
