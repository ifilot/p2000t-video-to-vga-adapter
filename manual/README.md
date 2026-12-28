<!--
SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
SPDX-License-Identifier: CC-BY-SA-4.0
-->

# Handleiding: video-naar-VGA-adapter

Dutch user manual for the P2000T video-to-VGA adapter and the
P2000T VID2VGA Capture viewer, written in LaTeX. It uses the same A4
two-column layout and monochrome line drawings as the manual of the SD-card
cartridge in `p2000t-sdcard`.

## Building the PDF

You need TeX Live with LuaLaTeX, `latexmk` and the `fontsize` package.
The six-page A4 layout uses 9.5 pt Noto Sans for body text. The fonts ship with TeX Live.

```sh
make            # or: latexmk
```

The PDF is written to `build/handleiding.pdf`. The `build/` folder is not tracked by git.

## Layout

| Path | Contents |
| --- | --- |
| `handleiding.tex` | Main document; `\versie` is the manual version, `\firmware` the firmware version it describes |
| `hoofdstukken/` | One file per chapter |
| `stijl/handleiding.sty` | House style: page layout, headings, warning boxes, pictograms, the status-LED drawing, callouts |
| `img/renders/` | Blender line drawings (committed) and their callout anchors (`*-anchors.tex`, generated) |
| `img/scherm-*.png` | Greyscale copies of the "no signal" screen, viewer and calibration dialog in `../assets/` (generated) |
| `render/` | Scripts that produce `img/renders/` and `img/scherm-*.png` |

## Regenerating the drawings

```sh
make tekeningen                     # all views
python3 render/render.py omslag     # a single view
python3 render/render.py --debug    # also print where every PCB part is
```

`render/render.py` prepares its inputs in `build/render-work/`:

- `board.glb`: the populated PCB, exported with `kicad-cli` from
  `../pcb/p2000t-video-to-vga-adapter.kicad_pcb`. The script first gives J1
  and J5 the DIN-6 and VGA models of `../pcb/components/3dmodels/`; the board
  file itself has no model for J1 and a missing path for J5. The Pico is
  the generic Raspberry Pi Pico model of the KiCad library.
- `feet.stl` contains the rubber feet exported with OpenSCAD from
  [the v2.1 source](../enclosure/p2000t-vga-enclosure.scad).

The tray, lid, BOOTSEL and reset buttons and integrated light pipe are
loaded directly from [the v2.1 printing files](../enclosure/).
The reset plunger matches the 4.3 mm switch in the KiCad model.

It then runs `render/scene.py` in Blender. The props of `render/props.py` (a
stylised P2000T, a laptop, a monitor, a USB charger, the heatsink and the
screws) are built from boxes and cylinders. The views are rendered with
Cycles, using the GPU through OptiX or CUDA when available. Freestyle draws
the outlines.

| Variable | Default |
| --- | --- |
| `BLENDER` | the newest Windows installation under `C:\Program Files\Blender Foundation`, else `blender` |
| `KICAD_CLI` | the newest Windows installation under `C:\Program Files\KiCad`, else `kicad-cli` |
| `OPENSCAD` | `openscad` |

Each view writes two files:

- `img/renders/<view>.png`: a greyscale image on white. Its resolution follows the width it is printed at in the manual (20 px/mm).
- `img/renders/<view>-anchors.tex`: TikZ coordinates of the parts the callouts point to, in units of the image width and height.

In the chapters, `\begin{tekening}{width}{renders/<view>}` loads the anchors file. The callout text is set in LaTeX, so a re-render does not move a label away from its part.

Positions in the enclosure frame (connector mouths, buttons, light pipe, screw
holes) are constants at the top of `render/render.py`, taken from the
enclosure source. If the enclosure or the board changes, check them with
`--debug` and re-render.

## Replacing the screen images

```sh
make schermen
```

`render/schermen.py` reads `no_connection/beacon.png`,
`capture-viewer-v1.1.0.png` and `calibration-scan-v1.1.0.png` from
`../assets/` and writes framed greyscale copies to `img/scherm-*.png`.
To save ink, it inverts the whole no-signal image, the viewer's picture
area and the graph in the calibration dialog.

The v1.1.0 examples use recorded Pico 2 USB data. The viewer screenshot
shows the test input as `USB replay`. A connected adapter shows a COM port.
When replacing screenshots, check the filenames and `INVERT` rectangles
in `render/schermen.py`, the callouts in `hoofdstukken/05-viewer.tex` and
the example scores in `hoofdstukken/05-kalibratie.tex`.
