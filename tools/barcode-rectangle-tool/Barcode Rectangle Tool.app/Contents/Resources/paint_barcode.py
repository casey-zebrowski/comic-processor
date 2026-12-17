#!/usr/bin/env python3
"""Paint a dark barcode cover with a light inset in a JPEG image."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def brightness(rgb: tuple[int, int, int]) -> int:
    return 2126 * rgb[0] + 7152 * rgb[1] + 722 * rgb[2]


def paint(path: Path, x: int, y: int, width: int, height: int, backup: bool = False) -> int:
    if backup:
        backup_path = path.parent / ".image-backup" / path.name
        backup_path.parent.mkdir(exist_ok=True)
        if not backup_path.exists():
            shutil.copy2(path, backup_path)
    with Image.open(path) as original:
        image = original.convert("RGB")
        pixels = list(image.getdata())
        darkest = min(pixels, key=brightness)
        lightest = max(pixels, key=brightness)
        left = max(0, min(image.width - 1, x))
        top = max(0, min(image.height - 1, y))
        right = max(left, min(image.width - 1, x + width - 1))
        bottom = max(top, min(image.height - 1, y + height - 1))
        border = max(1, round(image.width * 0.005 / 2))
        draw = ImageDraw.Draw(image)
        draw.rectangle((left, top, right, bottom), fill=darkest)
        inner = (left + border, top + border, right - border, bottom - border)
        if inner[0] <= inner[2] and inner[1] <= inner[3]:
            draw.rectangle(inner, fill=lightest)
        exif = original.getexif()
        image.save(path, "JPEG", quality=95, subsampling=0, exif=exif)
    return border


if __name__ == "__main__":
    try:
        arguments = sys.argv[1:]
        make_backup = "--backup" in arguments
        arguments = [argument for argument in arguments if argument != "--backup"]
        border_pixels = paint(Path(arguments[0]), *map(int, arguments[1:5]), backup=make_backup)
        backup_message = " Original saved in .image-backup/." if make_backup else ""
        print(f"Saved. Inset border: {border_pixels}px.{backup_message}")
    except (IndexError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
