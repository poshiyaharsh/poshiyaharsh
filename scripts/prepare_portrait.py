"""Preprocess a local personal photograph for the ASCII portrait pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path


def prepare_portrait(input_path: Path, output_path: Path, target_cols: int = 68) -> Path:
    """Validate, EXIF-orient, crop subject, suppress background, enhance contrast, and resize."""
    try:
        import cv2
        import numpy as np
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise RuntimeError(
            "Portrait preprocessing requires requirements/portrait.txt (Pillow, numpy, opencv-python-headless)."
        ) from exc

    if not input_path.exists():
        raise FileNotFoundError(f"Source portrait not found: {input_path}")

    img = Image.open(input_path)
    img = ImageOps.exif_transpose(img).convert("RGB")
    arr = np.array(img)

    # Optional rembg background removal if installed
    used_rembg = False
    try:
        from rembg import remove  # type: ignore

        arr = np.array(remove(img).convert("RGBA"))
        alpha = arr[:, :, 3:4] / 255.0
        bg = np.full_like(arr[:, :, :3], 0)
        arr = (arr[:, :, :3] * alpha + bg * (1.0 - alpha)).astype(np.uint8)
        used_rembg = True
    except ImportError:
        pass

    # Crop vertically/horizontally to frame head & shoulders cleanly
    ih, iw = arr.shape[:2]
    y1, y2 = int(ih * 0.16), int(ih * 0.80)
    x1, x2 = int(iw * 0.06), int(iw * 0.94)
    arr = arr[y1:y2, x1:x2]

    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

    # Suppress bright textured background when rembg is unavailable
    if not used_rembg:
        blurred_bg = cv2.GaussianBlur(gray, (9, 9), 0)
        bg_mask = blurred_bg > 175
        gray = gray.copy()
        gray[bg_mask] = 0

    clahe = cv2.createCLAHE(clipLimit=2.4, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    if not used_rembg:
        enhanced[bg_mask] = 0
    denoised = cv2.GaussianBlur(enhanced, (3, 3), 0)

    # Font aspect ratio compensation (~0.50 width/height for monospace glyphs)
    h, w = denoised.shape
    target_rows = max(20, int((h / w) * target_cols * 0.50))
    resized = cv2.resize(denoised, (target_cols, target_rows), interpolation=cv2.INTER_AREA)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(resized).save(output_path)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare local portrait image for ASCII conversion.")
    parser.add_argument("input", type=Path, help="Path to local high-resolution photograph")
    parser.add_argument("--output", type=Path, default=Path("private/source-prepped.png"))
    parser.add_argument("--cols", type=int, default=68, choices=[68, 80, 100, 120, 140])
    args = parser.parse_args()
    out = prepare_portrait(args.input, args.output, target_cols=args.cols)
    print(f"Prepared grayscale portrait at {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
