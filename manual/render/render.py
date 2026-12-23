# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the monochrome line drawings of the manual in Blender.

    python3 render.py [view ...] [--samples N] [--px-per-mm N] [--debug]

Builds its inputs in build/render-work/ next to the manual sources:

    board.glb       the populated PCB, exported with kicad-cli from
                    pcb/p2000t-video-to-vga-adapter.kicad_pcb, with the DIN-6
                    and VGA models of pcb/components/3dmodels/
    tray.stl,       the tray and the top plate of the v2 enclosure, exported with
    plate.stl       OpenSCAD from enclosure/p2000t-vga-enclosure-original.scad
                    in assembly position

Set BLENDER, KICAD_CLI and OPENSCAD to override the programs. By default
render.py uses the newest Windows installations of Blender and KiCad, else
`blender` and `kicad-cli` on the PATH, and `openscad` on the PATH.

Writes, next to the manual sources:
    img/renders/<view>.png          greyscale line drawing on white
    img/renders/<view>-anchors.tex  TikZ coordinates of the callout anchors,
                                    in units of the image width and height
"""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
MANUAL = HERE.parent
REPO = MANUAL.parent
WORK = MANUAL / "build" / "render-work"
OUTPUT = MANUAL / "img" / "renders"
BOARD = REPO / "pcb" / "p2000t-video-to-vga-adapter.kicad_pcb"
MODELS = REPO / "pcb" / "components" / "3dmodels"
ENCLOSURE = REPO / "enclosure" / "p2000t-vga-enclosure-original.scad"
PCB_CENTRE = (153.797, 82.55)        # KiCad point at the middle of the board
DNP = ["J2", "J3", "J4"]             # test headers: not fitted, left out of every drawing

# --------------------------------------------------------------------------
# Positions in the enclosure frame (mm): origin at the middle of the PCB, +X
# to the DIN socket, +Y to the back (USB), Z 0 the underside of the tray.
# Taken from the enclosure sources and the PCB.
# --------------------------------------------------------------------------
PCB_TOP = 5.2
PLATE_TOP = 9.4
DIN = (41.3, 13.9, PCB_TOP + 10.0)          # mouth of the DIN-6 socket
VGA = (-42.0, 6.65, PCB_TOP + 6.3)          # mouth of the VGA connector
USB = (-0.125, 27.0, PCB_TOP + 2.35)        # micro-USB of the Pico
LED = (-5.825, 20.7, PLATE_TOP)             # LED window
BOOTSEL = (-3.625, 13.5, PLATE_TOP)         # BOOTSEL window
RESET = (25.375, -26.67, PLATE_TOP)         # RESET window
HEATSINK = (-0.125, -0.5, 7.35)             # heatsink base, on the RP2040
OUT = 32.0                                  # arrow length of a plug, mm
SCREW_XY = [(-37.975, -30.48), (37.975, -30.48), (-37.975, 30.48), (37.975, 30.48)]

TOP = (0.0, 0.0, 1.0)
BACK = (0.0, 1.0, 0.0)
FRONT_LEFT = (-0.55, -1.0, 0.95)            # the usual 3D view: VGA, front, top
FRONT_RIGHT = (0.6, -1.0, 0.95)             # DIN, front, top
CLOSED = ["tray", "pcb", "heatsink", "plate", "screws"]
CASE = {"vga": {"at": VGA, "group": "pcb"}, "din": {"at": DIN, "group": "pcb"},
        "usb": {"at": USB, "group": "pcb"}, "led": {"at": LED}, "bootsel": {"at": BOOTSEL},
        "reset": {"at": RESET}, "heatsink": {"at": (HEATSINK[0], HEATSINK[1], 12.35),
                                             "group": "heatsink"}}

PCB_PARTS = ["A1", "J1", "J2", "J3", "J4", "J5", "SW1", "U1", "U2", "U3", "U4", "D1", "D2",
             "R27", "R25", "R33", "R40", "R34", "C1"]

VIEWS = [
    {   # title page: the closed adapter, large
        "name": "omslag",
        "groups": CLOSED,
        "direction": FRONT_LEFT, "up": TOP,
        "print_mm": 150,
        "outline_mm": 0.35, "detail_mm": 0.16,
    },
    {   # the closed adapter with its connectors and windows
        "name": "adapter-3d",
        "groups": CLOSED,
        "direction": FRONT_LEFT, "up": TOP,
        "print_mm": 80,
        "anchors": {k: CASE[k] for k in ("vga", "din", "led", "bootsel", "reset", "heatsink")},
    },
    # connecting: each connector with a point OUT mm out along its mating
    # direction, for the arrow of the plug
    {
        "name": "aansluiten-din",
        "groups": CLOSED,
        "direction": (1.0, -0.75, 0.75), "up": TOP,
        "print_mm": 50, "fit_anchors": True,
        "anchors": {"din": CASE["din"],
                    "din_out": {"at": (DIN[0] + OUT, DIN[1], DIN[2]), "group": "pcb"}},
    },
    {
        "name": "aansluiten-vga",
        "groups": CLOSED,
        "direction": (-1.0, -0.75, 0.75), "up": TOP,
        "print_mm": 50, "fit_anchors": True,
        "anchors": {"vga": CASE["vga"],
                    "vga_out": {"at": (VGA[0] - OUT, VGA[1], VGA[2]), "group": "pcb"}},
    },
    {
        "name": "aansluiten-usb",
        "groups": CLOSED,
        "direction": (0.55, 1.0, 0.8), "up": TOP,
        "print_mm": 50, "fit_anchors": True,
        "anchors": {"usb": {"at": (USB[0], USB[1] + 4.0, USB[2]), "group": "pcb"},
                    "usb_out": {"at": (USB[0], USB[1] + 4.0 + OUT, USB[2]), "group": "pcb"}},
    },
    {   # the populated board from above
        "name": "pcb-boven",
        "groups": ["pcb"],
        "direction": TOP, "up": BACK,
        "print_mm": 88,
        "anchors": {**{ref: {"ref": ref} for ref in PCB_PARTS},
                    "led": {"at": (LED[0], LED[1], 7.0), "group": "pcb"},
                    "bootsel": {"at": (BOOTSEL[0], BOOTSEL[1], 8.0), "group": "pcb"}},
    },
]

# --------------------------------------------------------------------------
# Pictograms, with the props of props.py. The P2000T stands at the origin
# with its front to -Y, the connectors at the back.
# --------------------------------------------------------------------------
PICTO_LINES = {"outline_mm": 0.2, "detail_mm": 0.09, "margin": 0.04}
PICTOGRAMS = [
    {   # the P2000T from behind: the RGB video socket
        "name": "picto-p2000t",
        "groups": ["computer"],
        "direction": (-0.75, 1.0, 0.7), "up": TOP,
        "print_mm": 40, **PICTO_LINES,
        "anchors": {"video": {"prop": "video"}},
    },
    {   # the closed adapter, small
        "name": "picto-adapter",
        "groups": CLOSED,
        "direction": FRONT_LEFT, "up": TOP,
        "print_mm": 30, **PICTO_LINES,
        "anchors": {k: CASE[k] for k in ("vga", "din", "usb")},
    },
    {   # a VGA monitor
        "name": "picto-monitor",
        "groups": ["monitor"],
        "direction": (0.45, -1.0, 0.35), "up": TOP,
        "print_mm": 34, **PICTO_LINES,
        "anchors": {"screen": {"prop": "monitor_screen"}},
    },
    {   # a USB charger
        "name": "picto-voeding",
        "groups": ["charger"],
        "direction": (-0.6, -1.0, 0.6), "up": TOP,
        "print_mm": 12, **PICTO_LINES,
        "anchors": {"usb": {"prop": "charger_usb"}},
    },
    {   # a laptop
        "name": "picto-pc",
        "groups": ["laptop"],
        "direction": (0.22, -1.0, 0.7), "up": TOP,
        "print_mm": 34, **PICTO_LINES,
    },
]
VIEWS += PICTOGRAMS


def windows_program(pattern):
    found = sorted(Path("/mnt/c/Program Files").glob(pattern))
    return str(found[-1]) if found else None


def blender_program():
    return (os.environ.get("BLENDER") or windows_program("Blender Foundation/Blender*/blender.exe")
            or shutil.which("blender") or "blender")


def kicad_program():
    return (os.environ.get("KICAD_CLI") or windows_program("KiCad/*/bin/kicad-cli.exe")
            or shutil.which("kicad-cli") or "kicad-cli")


def native(program, path):
    """A path as the program sees it: Windows programs get a Windows path."""
    if str(program).lower().endswith(".exe"):
        return subprocess.check_output(["wslpath", "-w", str(path)], text=True).strip()
    return str(path)


def footprint_span(text, reference):
    """Start and end (exclusive) of the footprint with this reference."""
    at = text.index(f'(property "Reference" "{reference}"')
    start = text.rindex("(footprint", 0, at)
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return start, i + 1
    raise SystemExit(f"{BOARD.name}: unbalanced footprint {reference}")


def set_model(text, reference, model):
    """Give a footprint exactly one 3D model: drop its own, add model."""
    start, end = footprint_span(text, reference)
    body = text[start:end]
    while "(model " in body:
        m = body.index("(model ")
        depth = 0
        for i in range(m, len(body)):
            depth += {"(": 1, ")": -1}.get(body[i], 0)
            if depth == 0:
                body = body[:m] + body[i + 1:]
                break
    body = body[:-1].rstrip() + (f'\n\t\t(model "{model}"\n\t\t\t(offset (xyz 0 0 0))'
                                 f'\n\t\t\t(scale (xyz 1 1 1))\n\t\t\t(rotate (xyz 0 0 0))\n\t\t)\n\t)')
    return text[:start] + body + text[end:]


def export_board():
    """The populated PCB as GLB, with the connector models of the repository."""
    kicad = kicad_program()
    text = BOARD.read_text(encoding="utf-8")
    for ref, model in (("J1", "SDF-60J.step"), ("J5", "ICD15S13E4GV00LF.step")):
        text = set_model(text, ref, native(kicad, MODELS / model).replace("\\", "/"))
    pcb = WORK / "board.kicad_pcb"
    pcb.write_text(text, encoding="utf-8")
    glb = WORK / "board.glb"
    subprocess.run([kicad, "pcb", "export", "glb", "--subst-models", "--include-silkscreen",
                    "-f", "-o", native(kicad, glb), native(kicad, pcb)], check=True)
    return glb


def export_enclosure():
    """Tray and plate of the v2 enclosure, in assembly position."""
    openscad = os.environ.get("OPENSCAD", "openscad")
    paths = {}
    for part, module in (("tray", "bottom"), ("plate", "top")):
        scad = WORK / f"{part}.scad"
        scad.write_text(f"use <{ENCLOSURE}>\n$fn = 96;\n{module}();\n", encoding="utf-8")
        stl = WORK / f"{part}.stl"
        subprocess.run([openscad, "--export-format", "binstl", "-o", str(stl), str(scad)],
                       check=True, stderr=subprocess.DEVNULL)
        paths[part] = stl
    return paths


def font_copy():
    """Noto Sans ExtraBold from TeX Live, copied where Windows Blender can read it."""
    source = Path(subprocess.check_output(["kpsewhich", "NotoSans-ExtraBold.ttf"], text=True).strip())
    target = WORK / source.name
    shutil.copyfile(source, target)
    return target


def config(blender, args, glb, stls):
    return {
        "glb": native(blender, glb),
        "tray": native(blender, stls["tray"]),
        "plate": native(blender, stls["plate"]),
        "pcb_centre": PCB_CENTRE,
        "heatsink_at": HEATSINK,
        "screw_xy": SCREW_XY,
        "screw_z": PLATE_TOP,
        "dnp": DNP,
        "dark": 0.50,
        "silk": 0.55,
        "font": native(blender, font_copy()),
        "views": VIEWS,
        "only": args.views,
        "samples": args.samples,
        "px_per_mm": args.px_per_mm,
        "outline_mm": 0.25,
        "detail_mm": 0.12,
        "out_dir": native(blender, WORK / "frames"),
        "debug": args.debug,
    }


def anchors_tex(meta):
    lines = [f"% Generated by render/render.py from {meta['name']}.png: do not edit.",
             "% Coordinates in units of the image width (x) and height (y), origin bottom left."]
    for name, (x, y) in sorted(meta["anchors"].items()):
        lines.append(f"\\coordinate ({name}) at ({x:.4f},{y:.4f});")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("views", nargs="*", help="views to render (default: all)")
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--px-per-mm", type=float, default=20.0)
    parser.add_argument("--debug", action="store_true",
                        help="print the bounding box of every PCB part in the enclosure frame")
    args = parser.parse_args()
    unknown = set(args.views) - {v["name"] for v in VIEWS}
    if unknown:
        raise SystemExit(f"Unknown views: {', '.join(sorted(unknown))}")

    blender = blender_program()
    (WORK / "frames").mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    glb = export_board()
    stls = export_enclosure()
    cfg = WORK / "config.json"
    cfg.write_text(json.dumps(config(blender, args, glb, stls), indent=1), encoding="utf-8")
    subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                    "--python", native(blender, HERE / "scene.py"), "--", native(blender, cfg)],
                   check=True)

    for view in VIEWS:
        if args.views and view["name"] not in args.views:
            continue
        frame = WORK / "frames" / f"{view['name']}.png"
        with Image.open(frame) as rgba:
            white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            white.alpha_composite(rgba.convert("RGBA"))
            white.convert("L").save(OUTPUT / f"{view['name']}.png", optimize=True,
                                    dpi=(args.px_per_mm * 25.4,) * 2)
        meta = json.loads((WORK / "frames" / f"{view['name']}.json").read_text())
        anchors = OUTPUT / f"{view['name']}-anchors.tex"
        if meta["anchors"]:
            anchors.write_text(anchors_tex(meta), encoding="utf-8")
        elif anchors.exists():
            anchors.unlink()
        print(f"wrote img/renders/{view['name']}.png", flush=True)


if __name__ == "__main__":
    main()
