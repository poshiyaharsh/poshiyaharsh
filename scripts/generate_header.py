"""Generate Concept A (Graphite Terminal) animated and static header SVGs."""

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
    terminal_frame,
)


def render_header_svg(theme_name: str, animated: bool = True) -> str:
    """Render the Graphite Terminal header SVG for the given theme."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    height = 258

    css = ""
    if animated:
        css = (
            "    @keyframes fadeSlide { from { opacity: 0; transform: translateY(6px); } "
            "to { opacity: 1; transform: translateY(0); } }\n"
            "    .s1 { opacity: 0; animation: fadeSlide 0.45s ease-out 0.10s forwards; }\n"
            "    .s2 { opacity: 0; animation: fadeSlide 0.45s ease-out 0.45s forwards; }\n"
            "    .s3 { opacity: 0; animation: fadeSlide 0.45s ease-out 0.80s forwards; }\n"
            "    .s4 { opacity: 0; animation: fadeSlide 0.45s ease-out 1.15s forwards; }\n"
            "    .s5 { opacity: 0; animation: fadeSlide 0.50s ease-out 1.50s forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) {\n"
            "      .s1, .s2, .s3, .s4, .s5 { opacity: 1; animation: none; transform: none; }\n"
            "    }\n"
        )

    c1 = ' class="mono s1"' if animated else ' class="mono"'
    c2 = ' class="mono s2"' if animated else ' class="mono"'
    c3 = ' class="mono s3"' if animated else ' class="mono"'
    c4 = ' class="mono s4"' if animated else ' class="mono"'
    c5 = ' class="mono s5"' if animated else ' class="mono"'
    g1 = ' class="s1"' if animated else ""
    g2 = ' class="s2"' if animated else ""
    g5 = ' class="s5"' if animated else ""

    title = f"{profile['display_name']} — {profile['role']}"
    desc = f"{profile['display_name']}. {profile['role']}. {profile['tagline']}"

    parts = [
        svg_header(width, height, title, desc, font_family, css),
        terminal_frame(width, height, palette, f"{profile['prompt']} ./initialize-profile"),
        monogram_mark(32, 54, palette, size=36),
        f'  <g{g1}>\n'
        f'    <text x="80" y="80" class="mono" font-size="29" font-weight="700" letter-spacing="1.5" '
        f'fill="{palette["text_primary"]}">{esc(profile["display_name"].upper())}</text>\n'
        f"  </g>\n",
        f'  <g{g2}>\n'
        f'    <text x="32" y="112" class="mono" font-size="14" font-weight="600" letter-spacing="1.2" '
        f'fill="{palette["accent_emerald"]}">{esc(profile["role"].upper())}</text>\n'
        f'    <text x="32" y="140" class="mono" font-size="13" fill="{palette["text_secondary"]}">'
        f'{esc(profile["tagline"])}</text>\n'
        f"  </g>\n",
        f'  <g{g5}>\n'
        f'    <rect x="32" y="166" width="136" height="26" rx="5" fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
        f'    <circle cx="46" cy="179" r="3.5" fill="{palette["accent_emerald"]}"/>\n'
        f'    <text x="58" y="183" class="mono" font-size="11" fill="{palette["text_primary"]}">{esc(profile["availability"])}</text>\n'
        f'    <rect x="178" y="166" width="132" height="26" rx="5" fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
        f'    <text x="192" y="183" class="mono" font-size="11" fill="{palette["accent_cyan"]}">{esc(profile["brand"])} {esc(profile["version"])}</text>\n'
        f"  </g>\n",
        f'  <rect x="520" y="58" width="348" height="168" rx="8" fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n',
        f'  <text x="538" y="84"{c1} font-size="12" fill="{palette["text_secondary"]}">$ ./initialize-profile --verbose</text>\n',
        f'  <text x="538" y="112"{c2} font-size="12" fill="{palette["accent_emerald"]}">[ OK ] <tspan fill="{palette["text_primary"]}">Developer identity loaded</tspan></text>\n',
        f'  <text x="538" y="138"{c3} font-size="12" fill="{palette["accent_emerald"]}">[ OK ] <tspan fill="{palette["text_primary"]}">Engineering env initialized</tspan></text>\n',
        f'  <text x="538" y="164"{c4} font-size="12" fill="{palette["accent_emerald"]}">[ OK ] <tspan fill="{palette["text_primary"]}">AI &amp; web systems ready</tspan></text>\n',
        f'  <text x="538" y="194"{c5} font-size="12" fill="{palette["accent_cyan"]}">[ READY ] <tspan fill="{palette["text_primary"]}">Welcome to my GitHub</tspan></text>\n',
        f'  <rect x="28" y="238" width="844" height="2" rx="1" fill="{palette["border"]}"/>\n',
        f'  <rect x="28" y="238" width="220" height="2" rx="1" fill="{palette["accent_emerald"]}"/>\n',
        "</svg>\n",
    ]
    return "".join(parts)


def build_header(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    """Generate header SVGs for requested themes and static variants."""
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "header.svg"
        atomic_write_text(out, render_header_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"header-{theme}.svg"
            atomic_write_text(static_out, render_header_svg(theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_header()
