"""Generate Featured Project Architecture Diagrams SVG (M7)."""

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

FLOWS = [
    ("KRISHISETU-AI", ["Farmer Input", "Python ML Core", "Decision Engine", "Vercel UI"], "emerald"),
    ("Clutch", ["Participants", "ASP.NET Core 8", "Team & Event API", "SQL Store"], "cyan"),
    ("Hackathon Agent", ["Prompt / Theme", "Gemini + Groq", "Agentic Refiner", "Project Spec"], "emerald"),
]


def render_project_architectures_svg(theme_name: str, animated: bool = True) -> str:
    """Render system flow diagrams for top featured projects."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    height = 264

    css = ""
    if animated:
        css = (
            "    @keyframes flowIn { from { opacity: 0; } to { opacity: 1; } }\n"
            "    .flow { opacity: 0; animation: flowIn 0.45s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .flow { opacity: 1; animation: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"Project Architecture Flows — {profile['display_name']}",
            "High-level system architecture flows for KRISHISETU-AI, Clutch, and Hackathon Idea Agent.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} ./projects --architecture"),
    ]

    for row_idx, (proj_name, nodes, acc_key) in enumerate(FLOWS):
        y = 58 + row_idx * 66
        accent = palette["accent_emerald"] if acc_key == "emerald" else palette["accent_cyan"]
        cls = f' class="flow" style="animation-delay: {0.12 * row_idx:.2f}s"' if animated else ""
        parts.append(f"  <g{cls}>\n")
        parts.append(
            f'    <text x="32" y="{y + 24}" class="mono" font-size="12" font-weight="700" '
            f'fill="{accent}">{esc(proj_name)}</text>\n'
        )

        start_x = 196
        box_w = 144
        gap = 24
        for n_idx, label in enumerate(nodes):
            bx = start_x + n_idx * (box_w + gap)
            parts.append(
                f'    <rect x="{bx}" y="{y}" width="{box_w}" height="38" rx="6" '
                f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
                f'    <text x="{bx + box_w // 2}" y="{y + 23}" text-anchor="middle" class="mono" '
                f'font-size="11" fill="{palette["text_primary"]}">{esc(label)}</text>\n'
            )
            if n_idx < len(nodes) - 1:
                ax1 = bx + box_w + 4
                ax2 = bx + box_w + gap - 4
                ay = y + 19
                parts.append(
                    f'    <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{accent}" stroke-width="1.5"/>\n'
                    f'    <polygon points="{ax2},{ay} {ax2 - 5},{ay - 3.5} {ax2 - 5},{ay + 3.5}" fill="{accent}"/>\n'
                )
        parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_project_architectures(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "project-arch.svg"
        atomic_write_text(out, render_project_architectures_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"project-arch-{theme}.svg"
            atomic_write_text(static_out, render_project_architectures_svg(theme, animated=False))
            written.append(static_out)
    return written
