<!--
SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
SPDX-License-Identifier: CERN-OHL-S-2.0
-->

# v2w enclosure for the Raspberry Pi Pico W

Use this pair with a first-generation **Pico W soldered flat** to the adapter.
Leave the tall test headers unpopulated. A socketed Pico or a Pico WH on
header pins needs a different plate height.

![Top and exploded views. A solid plate covers the antenna below the heatsink opening.](../assets/enclosure-v2w.jpg)

## Printing and assembly

1. Print [bottom_v2w.stl](bottom_v2w.stl) and [top_v2w.stl](top_v2w.stl)
   in the supplied orientations at 100% in mm. The top prints face down.
   Use unfilled, nonconductive plastic such as ordinary PLA or PETG.
2. Check that solder joints and trimmed leads clear the tray floor. There is
   1.6 mm under the PCB. Seat the adapter on the four bosses with USB facing
   the notch. The DIN and VGA connectors remain exposed.
3. Turn the plate over and align the four feet with the PCB holes. Check
   BOOTSEL and RESET access. The switches are recessed and may need a blunt
   plastic tool. The 11 mm square window fits a centred 9 × 9 mm heatsink.
4. Fit four M3 × 10 mm screws into the 2.7 mm plastic pilot holes. Tighten
   gently by hand. Keep metal, conductive coatings and cables away from the
   antenna at the end opposite USB, including underneath the adapter.

## Geometry

The tray keeps the v2 footprint (89.566 × 74.58 mm) and PCB position.
The rim and plate rise from 9.4 to 11.4 mm above the base. The connectors
and optional heatsink extend above that height. With a 1.6 mm carrier PCB,
the underside of the 1.5 mm plate is 4.7 mm above the carrier. The Pico W
shield reaches 2.66 mm above it, leaving about 2 mm of nominal air space.

The antenna and radio shield sit entirely inside the case. The full 1.5 mm
plate continues over both, with about 3.7 mm between the antenna PCB surface
and the plastic. The adapter PCB already has a copper keepout under the
antenna. Raising the plate leaves the Pico's position on the adapter unchanged.

The RP2040 opening moves 2.05 mm toward USB from v2.
The plate also has a separate LED opening and a wider USB plug entry.
These dimensions are based on [Raspberry Pi's Pico W STEP download](https://pip.raspberrypi.com/documents/RP-008318-DS)
and the adapter layout. See [Raspberry Pi's antenna guidance](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html#wireless-hardware-and-antenna).
The model checks geometry only. Physical fit and wireless performance still
need testing.

## Rebuilding

Open [the OpenSCAD source](p2000t-vga-enclosure-v2w.scad) and select
`assembly` or `exploded` for simplified component views. From this directory,
regenerate the print files with OpenSCAD 2021.01 or later.

```sh
openscad --export-format binstl -D 'part="bottom"' -o bottom_v2w.stl p2000t-vga-enclosure-v2w.scad
openscad --export-format binstl -D 'part="top"' -o top_v2w.stl p2000t-vga-enclosure-v2w.scad
```

Render `fitcheck` with F6. An empty object means there is no overlap between
the printed pieces or with the modelled hardware. A separate check keeps
printed material out of the first 3.5 mm above the antenna PCB.
The test allows 0.01 mm at the PCB support faces. To overlay the vendor
model in assembly coordinates, translate PicoW.stp by
(-10.627, -25.5, 6.1607) mm with no rotation.
