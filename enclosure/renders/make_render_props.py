# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Export the v2.1 hardware for blender_scene.py with OpenSCAD.

    python3 make_render_props.py OUTDIR
"""
from pathlib import Path
import subprocess
import sys

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
case = Path(__file__).resolve().parents[1] / "p2000t-vga-enclosure.scad"
# Five fins with rounded tips. The base sits at Z = 0.
heatsink = out / "heatsink.scad"
heatsink.write_text("""
$fn = 32;
translate([-4.5,-4.5,0]) cube([9,9,1]);
for (x = [-3.6:1.8:3.6]) {
    translate([x-.30,-4.5,.9]) cube([.6,9,3.8]);
    translate([x,4.5,4.7]) rotate([90,0,0]) linear_extrude(9)
        offset(r=.28) square([.79,.04],center=true);
}
""", encoding="utf-8")
for part in ("heatsink", "screw", "feet"):
    subprocess.run(["openscad", "--export-format", "binstl", "-D", f'part="{part}"',
                    "-o", out / f"{part}.stl", heatsink if part == "heatsink" else case],
                   check=True)
