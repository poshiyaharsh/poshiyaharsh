"""Generate Annual GitHub Activity Report SVG from real public data (M11)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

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


def render_annual_report_svg(
    contrib_data: dict[str, Any],
    repo_data: dict[str, Any],
    theme_name: str,
    animated: bool = True,
) -> str:
    """Render a factual year-in-review summary card SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    metrics = contrib_data.get("metrics", {})
    repos = repo_data.get("repositories", [])
    height = 204

    monthly = metrics.get("monthly", [])
    peak_month = "—"
    if monthly:
        best_m = max(
            monthly,
            key=lambda m: int(m.get("contributions") if m.get("contributions") is not None else m.get("active_days", 0)),
        )
        best_val = best_m.get("contributions") if best_m.get("contributions") is not None else best_m.get("active_days", 0)
        peak_month = f"{best_m['month']} ({best_val})"

    total_c = metrics.get("total_contributions")
    total_str = str(total_c) if total_c is not None else "N/A"
    active_days = metrics.get("active_days", 0)
    public_repos = len([r for r in repos if not r.get("archived")])
    longest_streak = f"{metrics.get('longest_streak', 0)} days"

    rows = [
        ("WINDOW", f"{contrib_data.get('start_date', '—')} → {contrib_data.get('end_date', '—')}", palette["text_primary"]),
        ("CONTRIBUTIONS", f"{total_str} total  •  {active_days} active days", palette["accent_emerald"]),
        ("PEAK MONTH", peak_month, palette["accent_cyan"]),
        ("REPOSITORIES", f"{public_repos} active public repositories  •  Longest streak: {longest_streak}", palette["text_primary"]),
    ]

    parts = [
        svg_header(
            width,
            height,
            f"Annual Activity Report — {profile['display_name']}",
            "Factual annual GitHub activity summary from public contributions and repositories.",
            font_family,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} ./annual-report --public-only"),
        f'  <rect x="28" y="52" width="{width - 56}" height="128" rx="8" '
        f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n',
    ]

    for idx, (label, val, col) in enumerate(rows):
        y = 80 + idx * 27
        parts.append(
            f'  <text x="46" y="{y}" class="mono" font-size="11" font-weight="700" '
            f'fill="{palette["text_secondary"]}">{esc(label.ljust(15))}</text>\n'
            f'  <text x="190" y="{y}" class="mono" font-size="12" font-weight="600" '
            f'fill="{col}">{esc(val)}</text>\n'
        )

    parts.append("</svg>\n")
    return "".join(parts)


def build_annual_report(themes: list[str] | None = None, include_static: bool = True) -> list[Path]:
    c_path = DATA_DIR / "contributions.json"
    r_path = DATA_DIR / "repositories.json"
    if not c_path.exists():
        return []
    contrib = load_json(c_path)
    repos = load_json(r_path) if r_path.exists() else {"repositories": []}
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "annual-report.svg"
        atomic_write_text(out, render_annual_report_svg(contrib, repos, theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"annual-report-{theme}.svg"
            atomic_write_text(static_out, render_annual_report_svg(contrib, repos, theme, animated=False))
            written.append(static_out)
    return written
