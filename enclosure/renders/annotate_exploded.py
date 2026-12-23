# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""
Draw the connection arrows and labels on the exploded-view render.

    python annotate_exploded.py render_exploded.png anchors_exploded.json out.png FONT_DIR

anchors_exploded.json is written by blender_scene.py while rendering the
exploded view: the pixel position of each connector mouth and of a point
20 mm out along its mating direction. FONT_DIR holds Inter-SemiBold.ttf and
Inter-Regular.ttf.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, anchors, out, fonts = sys.argv[1:5]
A = json.load(open(anchors))
S = 3                                     # supersampling for smooth lines
INK = (31, 35, 40, 255)
SUB = (88, 94, 102, 255)

# connector: (title, subtitle, run along the mating direction in px,
#             optional elbow (dx, dy) after the run, label side)
LABELS = {
    "din": ("To the P2000T", "RGB video, DIN-6", 330, None, "right"),
    "vga": ("To a monitor", "VGA", 250, None, "below"),
    "usb": ("To 5 V power", "micro-USB", 120, (-300, 0), "left"),
}

im = Image.open(src).convert("RGBA")
W, H = im.size
lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
f_title = ImageFont.truetype(os.path.join(fonts, "Inter-SemiBold.ttf"), 58 * S)
f_sub = ImageFont.truetype(os.path.join(fonts, "Inter-Regular.ttf"), 44 * S)
lw = 5 * S


def arrow(pts):
    pts = [(x * S, y * S) for x, y in pts]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    L, hw = 30 * S, 13 * S
    base = (x1 - L * math.cos(a), y1 - L * math.sin(a))
    d.line(pts[:-1] + [base], fill=INK, width=lw, joint="curve")
    d.polygon([(x1, y1),
               (base[0] + hw * math.sin(a), base[1] - hw * math.cos(a)),
               (base[0] - hw * math.sin(a), base[1] + hw * math.cos(a))], fill=INK)
    r = 9 * S
    x, y = pts[0]
    d.ellipse([x - r, y - r, x + r, y + r], fill=INK)


for k, (title, sub, run, elbow, side) in LABELS.items():
    (ax, ay), (bx, by) = A[k]["at"], A[k]["dir_to"]
    n = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / n, (by - ay) / n
    p0 = (ax + 10 * ux, ay + 10 * uy)
    p1 = (ax + run * ux, ay + run * uy)
    pts = [p0, p1] + ([(p1[0] + elbow[0], p1[1] + elbow[1])] if elbow else [])
    arrow(pts)
    tx, ty = pts[-1]
    gap = 22
    tw = max(d.textlength(title, font=f_title), d.textlength(sub, font=f_sub)) / S
    if side == "below":                   # under the arrow tip, kept inside the frame
        x, y = max(40, min(tx - tw / 2, W - 40 - tw)), ty + 36
    else:
        x, y = (tx + gap if side == "right" else tx - gap - tw), ty - 50
    d.text((x * S, y * S), title, font=f_title, fill=INK, anchor="la")
    d.text((x * S, (y + 66) * S), sub, font=f_sub, fill=SUB, anchor="la")

lay = lay.resize((W, H), Image.LANCZOS)
Image.alpha_composite(im, lay).convert("RGB").save(out)
print("wrote", out)
