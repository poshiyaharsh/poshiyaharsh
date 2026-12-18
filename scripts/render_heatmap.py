"""Render animated and static GitHub contribution heatmap SVGs from real data."""

from __future__ import annotations

from datetime import date, timedelta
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

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def build_calendar_grid(days: list[dict[str, Any]]) -> tuple[list[list[dict[str, Any] | None]], list[tuple[int, str]]]:
    """Arrange sorted contribution days into Sunday-start week columns and month labels."""
    if not days:
        return [], []

    by_date = {date.fromisoformat(d["date"]): d for d in days}
    min_d = min(by_date.keys())
    max_d = max(by_date.keys())

    # Align grid start to Sunday (Python weekday(): Mon=0 .. Sun=6 -> (weekday + 1) % 7 gives Sun=0)
    offset_to_sun = (min_d.weekday() + 1) % 7
    grid_start = min_d - timedelta(days=offset_to_sun)

    total_days = (max_d - grid_start).days + 1
    num_weeks = (total_days + 6) // 7

    weeks: list[list[dict[str, Any] | None]] = []
    month_labels: list[tuple[int, str]] = []
    seen_months: set[tuple[int, int]] = set()

    for w in range(num_weeks):
        col: list[dict[str, Any] | None] = []
        for r in range(7):
            cur = grid_start + timedelta(days=w * 7 + r)
            if cur < min_d or cur > max_d:
                col.append(None)
            else:
                entry = by_date.get(cur, {"date": cur.isoformat(), "level": 0, "count": 0})
                col.append(entry)
                ym_key = (cur.year, cur.month)
                if cur.day <= 7 and ym_key not in seen_months:
                    seen_months.add(ym_key)
                    month_labels.append((w, MONTH_NAMES[cur.month - 1]))
        weeks.append(col)

    return weeks, month_labels


def render_heatmap_svg(contrib_data: dict[str, Any], theme_name: str, animated: bool = True) -> str:
    """Render the contribution intelligence & heatmap SVG."""
    palette, font_family, width = get_theme(theme_name)
    profile = load_json(CONFIG_DIR / "profile.json")
    metrics = contrib_data["metrics"]
    days = contrib_data["days"]

    weeks, month_labels = build_calendar_grid(days)
    num_weeks = max(1, len(weeks))

    # Layout geometry inside 900px canvas
    grid_left = 68
    grid_right_pad = 32
    available_w = width - grid_left - grid_right_pad
    step = available_w / num_weeks
    cell_size = max(8.0, min(12.0, step - 3.0))
    cell_gap = max(2.0, step - cell_size)
    pitch = cell_size + cell_gap
    grid_top = 136
    height = 342

    css = ""
    if animated:
        css = (
            "    @keyframes cellIn { from { opacity: 0; } to { opacity: 1; } }\n"
            "    .cell { opacity: 0; animation: cellIn 0.35s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .cell { opacity: 1; animation: none; } }\n"
        )

    total_val = metrics.get("total_contributions")
    total_str = str(total_val) if total_val is not None else "N/A"
    active_str = str(metrics.get("active_days", 0))
    cur_streak = f"{metrics.get('current_streak', 0)}d"
    long_streak = f"{metrics.get('longest_streak', 0)}d"
    busiest = metrics.get("busiest_day")
    busiest_str = f"{busiest['count']} ({busiest['date'][5:]})" if busiest else "—"
    synced_date = (contrib_data.get("synced_at") or "")[:10] or "N/A"

    stat_cards = [
        ("TOTAL (1Y)", total_str, palette["accent_emerald"]),
        ("ACTIVE DAYS", active_str, palette["text_primary"]),
        ("CURRENT STREAK", cur_streak, palette["accent_cyan"]),
        ("LONGEST STREAK", long_streak, palette["text_primary"]),
        ("BUSIEST DAY", busiest_str, palette["accent_emerald"]),
    ]

    parts = [
        svg_header(
            width,
            height,
            f"GitHub Contribution Activity — {profile['display_name']}",
            f"Contribution calendar: {total_str} contributions, {active_str} active days.",
            font_family,
            css,
        ),
        terminal_frame(width, height, palette, f"{profile['prompt']} ./activity --last-year"),
    ]

    # Top stat strip (5 cards)
    card_w = 158
    card_gap = 12
    start_x = 32
    for idx, (label, val, color) in enumerate(stat_cards):
        cx = start_x + idx * (card_w + card_gap)
        parts.append(
            f'  <rect x="{cx}" y="52" width="{card_w}" height="48" rx="6" '
            f'fill="{palette["bg_card"]}" stroke="{palette["border"]}"/>\n'
            f'  <text x="{cx + 12}" y="70" class="mono" font-size="10" fill="{palette["text_secondary"]}">{esc(label)}</text>\n'
            f'  <text x="{cx + 12}" y="90" class="mono" font-size="15" font-weight="700" fill="{color}">{esc(val)}</text>\n'
        )

    # Month labels
    last_label_x = -999.0
    for w_idx, m_name in month_labels:
        lx = grid_left + w_idx * pitch
        if lx - last_label_x >= 28:
            parts.append(
                f'  <text x="{lx:.1f}" y="{grid_top - 10}" class="mono" font-size="10" '
                f'fill="{palette["text_secondary"]}">{esc(m_name)}</text>\n'
            )
            last_label_x = lx

    # Weekday labels (Mon, Wed, Fri)
    for row_idx, day_name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        ly = grid_top + row_idx * pitch + cell_size * 0.8
        parts.append(
            f'  <text x="32" y="{ly:.1f}" class="mono" font-size="10" '
            f'fill="{palette["text_secondary"]}">{day_name}</text>\n'
        )

    # Heatmap cells with subtle diagonal reveal
    levels = palette["heatmap_levels"]
    for w_idx, col in enumerate(weeks):
        for r_idx, entry in enumerate(col):
            if entry is None:
                continue
            lvl = max(0, min(4, int(entry.get("level", 0))))
            fill = levels[lvl]
            cx = grid_left + w_idx * pitch
            cy = grid_top + r_idx * pitch
            delay = min(2.2, (w_idx * 0.025) + (r_idx * 0.05))
            anim_attr = f' class="cell" style="animation-delay: {delay:.2f}s"' if animated else ""
            parts.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_size:.1f}" height="{cell_size:.1f}" '
                f'rx="2.5" fill="{fill}"{anim_attr}/>\n'
            )

    # Monthly contribution sparkline (last 12 months)
    monthly = metrics.get("monthly", [])[-12:]
    if monthly:
        spark_y = 258
        max_m = max((int(m.get("contributions") or m.get("active_days") or 1) for m in monthly), default=1) or 1
        bar_w = 52
        bar_gap = 14
        parts.append(
            f'  <text x="32" y="{spark_y + 18}" class="mono" font-size="10" '
            f'fill="{palette["text_secondary"]}">12M</text>\n'
        )
        for m_idx, m_item in enumerate(monthly):
            val = int(m_item.get("contributions") if m_item.get("contributions") is not None else m_item.get("active_days", 0))
            bh = max(3, int((val / max_m) * 24))
            bx = 68 + m_idx * (bar_w + bar_gap)
            by = spark_y + 24 - bh
            m_lbl = MONTH_NAMES[int(m_item["month"][5:7]) - 1]
            parts.append(
                f'  <rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="2" fill="{palette["accent_cyan"]}" opacity="0.8"/>\n'
                f'  <text x="{bx + bar_w / 2:.1f}" y="{spark_y + 38}" text-anchor="middle" class="mono" font-size="9" '
                f'fill="{palette["text_secondary"]}">{m_lbl}</text>\n'
            )

    # Footer row: Synced timestamp + intensity legend
    legend_y = height - 24
    parts.append(
        f'  <text x="32" y="{legend_y + 9}" class="mono" font-size="10.5" '
        f'fill="{palette["text_secondary"]}">Synced: {esc(synced_date)} UTC  •  Public GitHub Data</text>\n'
    )
    leg_x = width - 165
    parts.append(
        f'  <text x="{leg_x - 32}" y="{legend_y + 9}" class="mono" font-size="10" '
        f'fill="{palette["text_secondary"]}">Less</text>\n'
    )
    for i, col_hex in enumerate(levels):
        parts.append(
            f'  <rect x="{leg_x + i * 16}" y="{legend_y}" width="11" height="11" rx="2" fill="{col_hex}"/>\n'
        )
    parts.append(
        f'  <text x="{leg_x + 5 * 16 + 4}" y="{legend_y + 9}" class="mono" font-size="10" '
        f'fill="{palette["text_secondary"]}">More</text>\n'
    )

    parts.append("</svg>\n")
    return "".join(parts)


def build_heatmap(
    contrib_path: Path | None = None,
    themes: list[str] | None = None,
    include_static: bool = True,
) -> list[Path]:
    """Generate heatmap SVGs from data/contributions.json."""
    src = contrib_path or (DATA_DIR / "contributions.json")
    contrib_data = load_json(src)
    written: list[Path] = []
    for theme in themes or ["dark", "light"]:
        out = GENERATED_DIR / theme / "contributions.svg"
        atomic_write_text(out, render_heatmap_svg(contrib_data, theme, animated=True))
        written.append(out)
        if include_static:
            static_out = GENERATED_DIR / "static" / f"contributions-{theme}.svg"
            atomic_write_text(static_out, render_heatmap_svg(contrib_data, theme, animated=False))
            written.append(static_out)
    return written


if __name__ == "__main__":
    build_heatmap()
