"""Generate Technology Ecosystem Architecture SVG (M5)."""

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

LAYERS = [
    ("INTERFACE LAYER", "React.js  •  TypeScript  •  Tailwind CSS  •  Responsive Web", "emerald"),
    ("AI & AGENTIC LAYER", "Ollama  •  Local LLMs  •  Gemini / Groq  •  Agentic Workflows  •  NLP", "cyan"),
    ("APPLICATION & API", "Python / Django  •  Node.js / Express  •  ASP.NET Core 8 (C#)  •  PHP", "emerald"),
    ("DATA & INFRASTRUCTURE", "MySQL  •  MongoDB  •  SQL Server  •  Linux  •  GitHub Actions  •  Self-Hosted", "cyan"),
]


def render_ecosystem_svg(theme_name: str, animated: bool = True) -> str:
    """Render layered technology ecosystem architecture diagram."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    height = 314

    css = ""
    if animated:
        css = (
            "    @keyframes layerIn { from { opacity: 0; transform: translateY(4px); } "
            "to { opacity: 1; transform: translateY(0); } }\n"
            "    .layer { opacity: 0; animation: layerIn 0.4s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .layer { opacity: 1; animation: none; transform: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Technology Ecosystem Architecture — {profile['display_name']}",
            "Layered engineering architecture from UI to AI, APIs, Data, and Infrastructure.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} ./architecture --ecosystem"),
    ]

    for idx, (title, detail, acc_key) in enumerate(LAYERS):
        y = 54 + idx * 62
        accent = palette["accent_emerald"] if acc_key == "emerald" else palette["accent_cyan"]
        delay = 0.1 * idx
        cls = f' class="layer" style="animation-delay: {delay:.2f}s"' if animated else ""
        parts.append(f"  <g{cls}>\n")
        parts.append(
            f'    <rect x="28" y="{y}" width="{width - 56}" height="48" rx="8" '
            f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
            f'    <rect x="28" y="{y + 12}" width="3.5" height="24" rx="1.5" fill="{accent}"/>\n'
            f'    <text x="46" y="{y + 28}" class="mono" font-size="11.5" font-weight="700" '
            f'fill="{accent}">{esc(title)}</text>\n'
            f'    <text x="230" y="{y + 28}" class="mono" font-size="11.5" '
            f'fill="{palette["text_primary"]}">{esc(detail)}</text>\n'
        )
        if idx < len(LAYERS) - 1:
            parts.append(
                f'    <line x1="{width // 2}" y1="{y + 48}" x2="{width // 2}" y2="{y + 62}" '
                f'stroke="{palette["border"]}" stroke-width="1.5" stroke-dasharray="3,2"/>\n'
            )
        parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_ecosystem(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "ecosystem.svg"
        atomic_write_text(out, render_ecosystem_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"ecosystem-{theme}.svg"
            atomic_write_text(static_out, render_ecosystem_svg(theme, animated=False))
            written.append(static_out)
    return written
