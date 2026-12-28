# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Greyscale copies of the screen images for the manual.

    python3 render/schermen.py

Reads, from assets/ at the repository root:
    no_connection/beacon.png                             the "no signal" screen
    capture-viewer-v1.1.0.png                            the Windows viewer
    calibration-scan-v1.1.0.png                          the calibration dialog

and writes img/scherm-*.png next to the manual sources: greyscale, with a thin
black frame. The pages should not print large black fields: the artwork, a
picture on black, is inverted as a whole (a negative). In the viewer and
calibration dialog only the picture and chart are inverted.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
MANUAL = HERE.parent
ASSETS = MANUAL.parent / "assets"
OUTPUT = MANUAL / "img"
SCREENS = {
    "no_connection/beacon.png": "geen-signaal",
    "capture-viewer-v1.1.0.png": "viewer",
    "calibration-scan-v1.1.0.png": "kalibratie",
}
BORDER = 3       # px of frame
# Dark areas (left, top, right, bottom; exclusive). Measure for each new shot.
# None: the whole image.
INVERT = {
    "no_connection/beacon.png": None,
    "capture-viewer-v1.1.0.png": (10, 105, 1076, 791),
    "calibration-scan-v1.1.0.png": (19, 163, 603, 399),
}


def main():
    for source, target in SCREENS.items():
        with Image.open(ASSETS / source) as im:
            grey = ImageOps.autocontrast(im.convert("RGB").convert("L"), cutoff=0.5)
        if source in INVERT and INVERT[source] is None:
            grey = ImageOps.invert(grey)
        elif source in INVERT:
            box = INVERT[source]
            grey.paste(ImageOps.invert(grey.crop(box)), box[:2])
            ImageDraw.Draw(grey).rectangle((box[0], box[1], box[2] - 1, box[3] - 1),
                                           outline=150, width=1)
        framed = ImageOps.expand(grey, border=BORDER, fill=0)
        framed.save(OUTPUT / f"scherm-{target}.png", optimize=True)
        print(f"wrote img/scherm-{target}.png")


if __name__ == "__main__":
    main()
