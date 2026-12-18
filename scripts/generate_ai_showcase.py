"""Generate AI & Agentic AI Specialization Showcase SVG (M9)."""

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

PILLARS = [
    ("LOCAL LLM SYSTEMS", "Ollama  •  Offline Inference", "Privacy-first local model execution & prompting", "emerald"),
    ("AGENTIC AI WORKFLOWS", "Gemini  •  Groq  •  Tool Use", "Multi-step ideation, planning & evaluation agents", "cyan"),
    ("DATA & NLP PIPELINES", "Python  •  Pandas  •  Scikit-learn", "Structured text analysis, ML & automation scripts", "emerald"),
]


def render_ai_showcase_svg(theme_name: str, animated: bool = True) -> str:
    """Render the AI & Agentic AI specialization panel SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    height = 196

    css = ""
    if animated:
        css = (
            "    @keyframes aiIn { from { opacity: 0; transform: translateY(4px); } "
            "to { opacity: 1; transform: translateY(0); } }\n"
            "    .aicard { opacity: 0; animation: aiIn 0.4s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .aicard { opacity: 1; animation: none; transform: none; } }\n"
        )

    parts = [
        svg_header(
            width,
            height,
            f"AI & Agentic AI Specialization — {profile['display_name']}",
            "Local LLM integration, Agentic AI workflows, and NLP/ML engineering.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} cat ./ai-specialization.md"),
    ]

    card_w = 270
    gap = 17
    for idx, (title, sub, desc, acc_key) in enumerate(PILLARS):
        cx = 28 + idx * (card_w + gap)
        accent = palette["accent_emerald"] if acc_key == "emerald" else palette["accent_cyan"]
        cls = f' class="aicard" style="animation-delay: {0.1 * idx:.2f}s"' if animated else ""
        parts.append(f"  <g{cls}>\n")
        parts.append(
            f'    <rect x="{cx}" y="54" width="{card_w}" height="118" rx="8" '
            f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
            f'    <rect x="{cx}" y="68" width="3" height="18" rx="1.5" fill="{accent}"/>\n'
            f'    <text x="{cx + 14}" y="82" class="mono" font-size="11.5" font-weight="700" fill="{accent}">{esc(title)}</text>\n'
            f'    <text x="{cx + 14}" y="106" class="mono" font-size="11" font-weight="600" fill="{palette["text_primary"]}">{esc(sub)}</text>\n'
            f'    <text x="{cx + 14}" y="130" class="mono" font-size="10" fill="{palette["text_secondary"]}">{esc(desc[:36])}</text>\n'
            f'    <text x="{cx + 14}" y="146" class="mono" font-size="10" fill="{palette["text_secondary"]}">{esc(desc[36:].strip())}</text>\n'
        )
        parts.append("  </g>\n")

    parts.append("</svg>\n")
    return "".join(parts)


def build_ai_showcase(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "ai-showcase.svg"
        atomic_write_text(out, render_ai_showcase_svg(theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"ai-showcase-{theme}.svg"
            atomic_write_text(static_out, render_ai_showcase_svg(theme, animated=False))
            written.append(static_out)
    return written
