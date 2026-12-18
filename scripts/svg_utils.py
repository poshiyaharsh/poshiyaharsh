"""Shared SVG, theme, configuration, and atomic I/O utilities for HARSH.DEV."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
GENERATED_DIR = ASSETS_DIR / "generated"
PROJECTS_ASSETS_DIR = ASSETS_DIR / "projects"


def load_json(path: Path) -> Any:
    """Load and parse a UTF-8 JSON file."""
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write text to a file using a temporary file in the same directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_json(path: Path, data: Any) -> None:
    """Atomically write pretty-printed JSON with trailing newline."""
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def esc(value: Any) -> str:
    """Escape text for safe XML/SVG embedding."""
    return escape(str(value), {'"': "&quot;", "'": "&apos;"})


def get_theme(theme_name: str) -> tuple[dict[str, Any], str, int]:
    """Return (palette, font_family, canvas_width) for 'dark' or 'light'."""
    cfg = load_json(CONFIG_DIR / "theme.json")
    themes = cfg["themes"]
    if theme_name not in themes:
        raise ValueError(f"Unsupported theme: {theme_name!r}")
    return themes[theme_name], cfg["font_family"], int(cfg.get("canvas_width", 900))


def svg_header(
    width: int,
    height: int,
    title: str,
    desc: str,
    font_family: str,
    extra_css: str = "",
) -> str:
    """Build the opening <svg> tag, accessibility metadata, and base stylesheet."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"  <desc>{esc(desc)}</desc>\n"
        f"  <style>\n"
        f"    .mono {{ font-family: {font_family}; }}\n"
        f"{extra_css}"
        f"  </style>\n"
    )


def terminal_frame(
    width: int,
    height: int,
    palette: dict[str, str],
    title_text: str,
    rx: int = 12,
) -> str:
    """Render the Graphite Terminal outer window frame and top bar."""
    return (
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" '
        f'rx="{rx}" fill="{palette["bg_primary"]}" stroke="{palette["border"]}" stroke-width="1.5"/>\n'
        f'  <rect x="1.5" y="1.5" width="{width - 3}" height="34" rx="{rx - 1}" fill="{palette["bg_secondary"]}"/>\n'
        f'  <rect x="1.5" y="24" width="{width - 3}" height="12" fill="{palette["bg_secondary"]}"/>\n'
        f'  <line x1="1" y1="36" x2="{width - 1}" y2="36" stroke="{palette["border"]}" stroke-width="1"/>\n'
        f'  <circle cx="22" cy="18.5" r="5" fill="{palette["accent_red"]}" opacity="0.85"/>\n'
        f'  <circle cx="39" cy="18.5" r="5" fill="{palette["accent_amber"]}" opacity="0.85"/>\n'
        f'  <circle cx="56" cy="18.5" r="5" fill="{palette["accent_emerald"]}" opacity="0.85"/>\n'
        f'  <text x="{width // 2}" y="22.5" text-anchor="middle" class="mono" '
        f'font-size="11.5" fill="{palette["text_secondary"]}">{esc(title_text)}</text>\n'
    )


def truncate_text(text: str, max_len: int) -> str:
    """Truncate text cleanly with an ellipsis if it exceeds max_len."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def monogram_mark(x: int, y: int, palette: dict[str, str], size: int = 34) -> str:
    """Render an original geometric HP developer monogram vector mark."""
    s = size / 34.0
    return (
        f'  <g transform="translate({x}, {y}) scale({s:.3f})">\n'
        f'    <rect x="0" y="0" width="34" height="34" rx="7" fill="{palette["bg_card"]}" '
        f'stroke="{palette["accent_emerald"]}" stroke-width="1.4"/>\n'
        f'    <path d="M8 9 V25 M8 17 H16 M16 9 V25" fill="none" stroke="{palette["text_primary"]}" '
        f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'    <path d="M20 25 V9 H24.5 C26.8 9 27.8 10.4 27.8 12.6 C27.8 14.8 26.8 16.2 24.5 16.2 H20" '
        f'fill="none" stroke="{palette["accent_cyan"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f"  </g>\n"
    )
