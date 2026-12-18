"""Convert a prepared grayscale portrait into ASCII JSON and terminal scan-reveal SVGs."""

from __future__ import annotations

import argparse
from pathlib import Path

from svg_utils import (
    DATA_DIR,
    GENERATED_DIR,
    atomic_write_json,
    atomic_write_text,
    esc,
    get_theme,
    svg_header,
)

DENSITY_RAMP = " .`:-=+*cs#%@"


def image_to_ascii_lines(prepped_path: Path) -> list[str]:
    """Map grayscale pixels to ASCII density characters."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required for ASCII portrait generation.") from exc

    img = Image.open(prepped_path).convert("L")
    w, h = img.size
    pixels = list(img.getdata())
    ramp_len = len(DENSITY_RAMP) - 1

    lines: list[str] = []
    for y in range(h):
        row = pixels[y * w : (y + 1) * w]
        chars = [DENSITY_RAMP[(px * ramp_len) // 255] for px in row]
        lines.append("".join(chars))
    return lines


def render_portrait_svg(lines: list[str], theme_name: str, animated: bool = True) -> str:
    """Render standalone ASCII portrait SVG with row-by-row terminal scan reveal."""
    palette, font_family, _ = get_theme(theme_name)
    cols = max((len(l) for l in lines), default=80)
    line_h = 9.0
    width = max(360, int(cols * 4.8) + 32)
    height = max(240, int(len(lines) * line_h) + 32)

    css = ""
    if animated:
        css = (
            "    @keyframes scanRow { from { opacity: 0; } to { opacity: 1; } }\n"
            "    .arow { opacity: 0; animation: scanRow 0.25s ease-out forwards; }\n"
            "    @media (prefers-reduced-motion: reduce) { .arow { opacity: 1; animation: none; } }\n"
        )

    parts = [
        svg_header(width, height, "ASCII Developer Portrait", "Monochrome ASCII portrait.", font_family, css),
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="8" '
        f'fill="{palette["bg_card"]}" stroke="{palette["border"]}" stroke-width="1.5"/>\n',
    ]
    for idx, line in enumerate(lines):
        y = 22 + idx * line_h
        delay = min(3.2, idx * 0.045)
        anim = f' class="mono arow" style="animation-delay: {delay:.2f}s"' if animated else ' class="mono"'
        parts.append(
            f'  <text x="16" y="{y:.1f}"{anim} font-size="7.5" xml:space="preserve" '
            f'fill="{palette["text_primary"]}">{esc(line)}</text>\n'
        )
    parts.append("</svg>\n")
    return "".join(parts)


def build_ascii_portrait(prepped_path: Path) -> list[Path]:
    """Generate portrait_ascii.json and animated/static dark+light SVGs."""
    lines = image_to_ascii_lines(prepped_path)
    atomic_write_json(DATA_DIR / "portrait_ascii.json", {"lines": lines})

    written: list[Path] = []
    for theme in ("dark", "light"):
        out = GENERATED_DIR / theme / "portrait.svg"
        atomic_write_text(out, render_portrait_svg(lines, theme, animated=True))
        written.append(out)
        static_out = GENERATED_DIR / "static" / f"portrait-{theme}.svg"
        atomic_write_text(static_out, render_portrait_svg(lines, theme, animated=False))
        written.append(static_out)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ASCII portrait SVGs from prepped image.")
    parser.add_argument("prepped", type=Path, help="Path to prepared grayscale image")
    args = parser.parse_args()
    files = build_ascii_portrait(args.prepped)
    print(f"Generated {len(files)} portrait SVG variants")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
