#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build three static 40 by 24 SAA5050 pages for the SLOT1 edge test."""

import sys
from pathlib import Path

BLACK, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE = range(8)
NEW_BACKGROUND = 29
GRAPHICS = 16
LEFT, RIGHT, FULL = 0x35, 0x6A, 0x7F  # contiguous sixel blocks


def colors(bg, fg):
    # Black is the default background. Keep the same three-cell indent.
    return bytes([bg, NEW_BACKGROUND, fg]) if bg else b"  " + bytes([fg])


def page(number, title, caption, rows):
    header = colors(BLUE, WHITE) + f" P2000T    {title:<19}  {number}/3".encode()
    footer = b"\x06 1 TEXT      2 COLORS      3 ALIGNMENT"
    lines = [header, b"\x03" + caption.center(39).encode(), *rows, b"", footer]
    if len(lines) != 24:
        raise ValueError(f"{title} has {len(lines)} rows")
    for i, line in enumerate(lines):
        if len(line) > 40 or 8 in line or any(c > 127 for c in line):
            raise ValueError(f"Invalid or flashing row {i} on {title}: {line!r}")
    return b"".join(line.ljust(40) for line in lines)


def lettering():
    # Keep the two original problem strings on viewer lines 340 and 360.
    samples = [
        "VENSTER OP DE WERELD   01234567",
        "NOS EN P2000T TELETEKST   89:01",
        "MWNXVKZ / MWNXVKZ / MWNXVKZ",
        "HI1lI  O08B  HI1lI  O08B  HI1lI",
        "P2000T     P2000T     P2000T",
    ]
    rows = []
    for band, (bg, fg) in zip("ABCD", [(BLUE, WHITE), (WHITE, BLUE)] * 2):
        for i, sample in enumerate(samples, 1):
            rows.append(colors(bg, fg) + f" {band}{i}  {sample}".encode())
    return page(1, "LETTER EDGES", "COMPARE A/C WITH B/D", rows)


def transitions():
    pairs = [
        ("K-R", BLACK, RED), ("K-G", BLACK, GREEN), ("K-B", BLACK, BLUE),
        ("K-W", BLACK, WHITE), ("B-W", BLUE, WHITE), ("W-B", WHITE, BLUE),
        ("R-C", RED, CYAN), ("G-M", GREEN, MAGENTA), ("B-Y", BLUE, YELLOW),
        ("R-G", RED, GREEN),
    ]
    rows = []
    for index, (name, bg, fg) in enumerate(pairs):
        label = f"{chr(65 + index)} {name} ".encode()
        blocks = colors(bg, GRAPHICS + fg)
        rows.append(label + blocks + bytes([LEFT]) * 31)
        rows.append(b"      " + blocks + bytes([FULL, 32]) * 15 + bytes([FULL]))
    return page(2, "COLOR EDGES", "K BLACK   W WHITE   FINE / WIDE", rows)


def alignment():
    rows = []
    pairs = [(BLACK, WHITE), (BLUE, WHITE), (WHITE, BLUE), (BLACK, BLUE)]
    for band, (bg, fg) in zip("ABCD", pairs):
        text = colors(bg, fg)
        blocks = colors(bg, GRAPHICS + fg)
        ticks = blocks + bytes([LEFT, 32, 32, RIGHT, 32, 32]) * 6 + bytes([LEFT])
        rows.extend([
            text + (f"{band} I1I MW 08 " * 3).encode(),
            ticks,
            blocks + bytes([FULL]) * 37,
            ticks,
            text + b"IIIIIIIIIIII IIIIIIIIIIII IIIIIIIIIII",
        ])
    return page(3, "ALIGNMENT", "LEFT          CENTER          RIGHT", rows)


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(lettering() + transitions() + alignment())
