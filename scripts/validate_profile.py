"""Validate generated SVGs, README compatibility, security, and asset size budgets."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from svg_utils import ASSETS_DIR, CONFIG_DIR, ROOT_DIR, load_json

MAX_SVG_BYTES = 200 * 1024
MAX_TOTAL_ASSETS_BYTES = 1024 * 1024
UNSAFE_SVG_PATTERNS = [
    re.compile(r"<script\b", re.IGNORECASE),
    re.compile(r"\bon[a-z]+\s*=", re.IGNORECASE),
    re.compile(r"javascript:", re.IGNORECASE),
    re.compile(r"https?://", re.IGNORECASE),
]


def validate_svg_file(svg_path: Path) -> list[str]:
    """Validate XML well-formedness, security rules, and file size of an SVG."""
    errors: list[str] = []
    size = svg_path.stat().st_size
    if size > MAX_SVG_BYTES:
        errors.append(f"{svg_path.relative_to(ROOT_DIR)}: size {size}B exceeds 200KB budget")

    content = svg_path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(content)
        if not root.tag.endswith("svg"):
            errors.append(f"{svg_path.relative_to(ROOT_DIR)}: root tag is not <svg>")
    except ET.ParseError as exc:
        errors.append(f"{svg_path.relative_to(ROOT_DIR)}: invalid XML ({exc})")

    sanitized_for_url_check = content.replace('xmlns="http://www.w3.org/2000/svg"', "")
    for pat in UNSAFE_SVG_PATTERNS:
        if pat.search(sanitized_for_url_check):
            errors.append(f"{svg_path.relative_to(ROOT_DIR)}: matched forbidden pattern {pat.pattern}")

    return errors


def validate_readme(readme_path: Path) -> list[str]:
    """Validate README.md GitHub compatibility and local asset references."""
    errors: list[str] = []
    if not readme_path.exists():
        return ["README.md is missing"]

    text = readme_path.read_text(encoding="utf-8")
    for forbidden in ("<script", "<iframe", "<style", "skillicons.dev", "streak-stats", "readme-typing-svg"):
        if forbidden in text.lower():
            errors.append(f"README.md contains forbidden/legacy reference: {forbidden}")

    # Verify all relative ./assets/... paths exist
    for match in re.findall(r'(?:src|srcset)="(\./assets/[^"]+)"', text):
        target = ROOT_DIR / match.lstrip("./")
        if not target.exists():
            errors.append(f"README.md references missing asset: {match}")

    return errors


def _hex_to_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _relative_luminance(hex_color: str) -> float:
    def chan(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = _hex_to_rgb(hex_color)
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between two hex colors."""
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def validate_theme_contrast() -> list[str]:
    """Ensure theme text and accent colors meet WCAG AA readability against card backgrounds."""
    errors: list[str] = []
    themes = load_json(CONFIG_DIR / "theme.json")["themes"]
    for tname, pal in themes.items():
        bg = pal["bg_card"]
        if contrast_ratio(pal["text_primary"], bg) < 4.5:
            errors.append(f"theme.{tname}: text_primary fails 4.5:1 contrast on bg_card")
        if contrast_ratio(pal["text_secondary"], bg) < 4.5:
            errors.append(f"theme.{tname}: text_secondary fails 4.5:1 contrast on bg_card")
        if contrast_ratio(pal["accent_emerald"], bg) < 3.0:
            errors.append(f"theme.{tname}: accent_emerald fails 3.0:1 contrast on bg_card")
        if contrast_ratio(pal["accent_cyan"], bg) < 3.0:
            errors.append(f"theme.{tname}: accent_cyan fails 3.0:1 contrast on bg_card")
    return errors


def validate_all() -> tuple[list[str], dict[str, int]]:
    """Run all validation checks and return (errors, stats)."""
    errors: list[str] = []
    for cfg_name in ("profile.json", "theme.json", "skills.json", "projects.json", "achievements.json"):
        cfg_path = CONFIG_DIR / cfg_name
        if not cfg_path.exists():
            errors.append(f"Missing config file: config/{cfg_name}")
        else:
            load_json(cfg_path)

    svg_files = sorted(ASSETS_DIR.rglob("*.svg")) if ASSETS_DIR.exists() else []
    total_bytes = 0
    max_file_bytes = 0
    for svg in svg_files:
        sz = svg.stat().st_size
        total_bytes += sz
        max_file_bytes = max(max_file_bytes, sz)
        errors.extend(validate_svg_file(svg))

    # Measure primary dark/light loaded assets (excluding static/ fallbacks)
    loaded_bytes = sum(
        p.stat().st_size
        for p in svg_files
        if "static" not in p.parts
    )
    if loaded_bytes > MAX_TOTAL_ASSETS_BYTES:
        errors.append(f"Total loaded SVG assets ({loaded_bytes}B) exceed 1MB budget")

    errors.extend(validate_readme(ROOT_DIR / "README.md"))
    errors.extend(validate_theme_contrast())

    stats = {
        "svg_count": len(svg_files),
        "total_bytes": total_bytes,
        "loaded_bytes": loaded_bytes,
        "max_svg_bytes": max_file_bytes,
    }
    return errors, stats


def main() -> int:
    errors, stats = validate_all()
    print(
        f"Validated {stats['svg_count']} SVGs | "
        f"loaded={stats['loaded_bytes'] / 1024:.1f}KB | "
        f"max={stats['max_svg_bytes'] / 1024:.1f}KB"
    )
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    print("All profile validation checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
