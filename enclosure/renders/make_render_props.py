# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""
Props for blender_scene.py: a 9x9x5 mm heatsink and an M3x8 socket head screw.

    python make_render_props.py OUTDIR     (requires CadQuery)
"""
import math, sys, cadquery as cq
out = sys.argv[1]
# 9x9x5 mm extruded aluminium heatsink, 5 fins with rolled tops, fins run along Y
L, W, H, base = 9.0, 9.0, 5.0, 1.0
hs = cq.Workplane().box(W, L, base, centered=(True, True, False))
for i in range(5):
    x = -3.6 + 1.8 * i
    hs = hs.union(cq.Workplane().box(0.6, L, H - base - 0.5, centered=(True, True, False)).translate((x, 0, base - 0.01)))
    cap = cq.Workplane().box(1.35, L, 0.6, centered=(True, True, False)).translate((x, 0, H - 0.6))
    hs = hs.union(cap.edges("|Y").fillet(0.28))
hs = hs.edges("|Y and <Z").fillet(0.2)
cq.exporters.export(hs, f"{out}/heatsink.stl", tolerance=0.01, angularTolerance=0.1)
# DIN 912 M3x8 socket head cap screw, head underside at z=0
head = cq.Workplane().circle(2.75).extrude(3.0).faces(">Z").edges().fillet(0.35)
head = head.cut(cq.Workplane().polygon(6, 2.5 / math.cos(math.radians(30))).extrude(1.6).translate((0, 0, 3.0 - 1.6 + 0.01)))
head = head.cut(cq.Workplane().add(cq.Solid.makeCone(1.25, 0.0, 0.7, cq.Vector(0, 0, 1.42), cq.Vector(0, 0, -1))))
screw = head.union(cq.Workplane().circle(1.5).extrude(-8.0).faces("<Z").edges().chamfer(0.3))
cq.exporters.export(screw, f"{out}/screw.stl", tolerance=0.005, angularTolerance=0.08)
print("ok")
