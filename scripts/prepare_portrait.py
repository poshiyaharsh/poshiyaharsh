"""Preprocess a local personal photograph for the ASCII portrait pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path


def prepare_portrait(input_path: Path, output_path: Path, target_cols: int = 100) -> Path:
    """Validate, EXIF-orient, enhance contrast (CLAHE), and resize a portrait image."""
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
    try:
        from rembg import remove  # type: ignore

        arr = np.array(remove(img).convert("RGBA"))
        alpha = arr[:, :, 3:4] / 255.0
        bg = np.full_like(arr[:, :, :3], 18)
        arr = (arr[:, :, :3] * alpha + bg * (1.0 - alpha)).astype(np.uint8)
    except ImportError:
        pass

    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    denoised = cv2.GaussianBlur(enhanced, (3, 3), 0)

    # Font aspect ratio compensation (~0.52 width/height for monospace glyphs)
    h, w = denoised.shape
    target_rows = max(20, int((h / w) * target_cols * 0.52))
    resized = cv2.resize(denoised, (target_cols, target_rows), interpolation=cv2.INTER_AREA)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(resized).save(output_path)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare local portrait image for ASCII conversion.")
    parser.add_argument("input", type=Path, help="Path to local high-resolution photograph")
    parser.add_argument("--output", type=Path, default=Path("private/source-prepped.png"))
    parser.add_argument("--cols", type=int, default=100, choices=[80, 100, 120, 140])
    args = parser.parse_args()
    out = prepare_portrait(args.input, args.output, target_cols=args.cols)
    print(f"Prepared grayscale portrait at {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
