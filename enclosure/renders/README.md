<!--
SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
SPDX-License-Identifier: CERN-OHL-S-2.0
-->

# Colour renders of the v2.1 adapter

The Blender scene reads the [v2.1 print meshes](../README.md) in assembly
coordinates. The buttons and clear light pipe stay in the lid for the
exploded view. The 4.3 mm reset plunger matches the switch in KiCad.
See the [manual workflow](../../manual/README.md) for the monochrome drawings.

Run from the repository root with KiCad 10, Blender 4.5, OpenSCAD, Python
with Pillow, ImageMagick and the Inter Regular and SemiBold TTF files.
Extract Raspberry Pi's [Pico 2 STEP archive](https://pip.raspberrypi.com/documents/RP-009061-CA)
into `build/render/`, keeping `rpi_pico2.step` and its licence there.
Set `INTER_DIR` to the directory containing the fonts. For WSL with
Windows Blender, pass the script and work directory through `wslpath -w`.

```sh
python3 enclosure/renders/make_render_props.py build/render
python3 - <<'PY'
from pathlib import Path
from manual.render.render import export_board

work = Path("build/render").resolve()
export_board(work, work / "rpi_pico2.step", include_pads=True)
PY
blender -b --factory-startup --python-exit-code 1 \
    --python enclosure/renders/blender_scene.py -- "$PWD/build/render" \
    256 100 exploded,pcb,front,back,top,vga,din,dinback,parts
out=build/render/out
python3 enclosure/renders/annotate_exploded.py "$out/render_exploded.png" \
    "$out/anchors_exploded.json" "$out/render_exploded_annotated.png" "$INTER_DIR"
cp "$out"/render_*.png enclosure/renders/
convert "$out/render_parts.png" -quality 92 enclosure/parts.jpg
convert "$out/render_exploded_annotated.png" -resize 1600x -quality 92 assets/render-exploded.jpg
for view in pcb front back; do
    convert "$out/render_$view.png" -resize 1600x -quality 92 "assets/render-$view.jpg"
done
```

The annotation layout uses the full 2000 × 1500 pixel exploded view.
