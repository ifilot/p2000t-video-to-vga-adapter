<!--
SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
SPDX-License-Identifier: CERN-OHL-S-2.0
-->

# P2000T video-to-VGA enclosure v2.1

For the [P2000T adapter PCB](../pcb/p2000t-video-to-vga-adapter.kicad_pcb)
with a **Pico 2 soldered flat** and J2, J3 and J4 left unpopulated. Use the
[v2w enclosure](v2w.md) for a Pico W. Socketed modules need more height.

<a href="../assets/render-front.jpg"><img src="../assets/render-front.jpg" alt="VGA side with the front grips and lid opening notch" width="49%"></a>
<a href="../assets/render-back.jpg"><img src="../assets/render-back.jpg" alt="DIN-6 and micro-USB side with BOOTSEL beside the light pipe" width="49%"></a>

This adaptation of the [P2000M v2.1 case](https://github.com/ifilot/p2000m-video-to-vga-adapter/tree/HEAD/enclosure/v2.1)
moves the left wall and posts in by 0.254 mm, moves the VGA opening
3 mm towards the front, and replaces the DIN-5 and RCA layout with a
single DIN-6 opening on the right. The lid has an 11 mm square window
for a centred 9 × 9 mm heatsink. Use [bottom.stl](bottom.stl) and
[top.stl](top.stl) together with M3 × 8 mm screws. Earlier halves and
longer screws do not fit this design.

## Printing

Measure the unpressed SW1 actuator from the **top of the adapter PCB**.
The standard projects assume the 5.5 mm switch used on the P2000M.
The [P2000T STEP assembly](../pcb/p2000t-vga-v1.step) shows a 4.3 mm
switch. Choose the plunger to match the fitted part.

| SW1 height | Plunger length | STL | Prusa XL replacement |
| --- | ---: | --- | --- |
| 5.5 mm | 2.7 mm | [reset.stl](reset.stl) | [reset-XL.3mf](reset-XL.3mf) |
| 4.3 mm | 3.9 mm | [reset-4.3.stl](reset-4.3.stl) | [reset-4.3-XL.3mf](reset-4.3-XL.3mf) |

Print at 100% in millimetres. The individual STLs use assembly coordinates.
Place each part on the bed after orienting it.

| Part | Orientation |
| --- | --- |
| [Tray](bottom.stl) | Base down. Check bridging over the four foot recesses. |
| [Lid](top.stl) | Outside face down. Check the screw seats in the slicer. |
| [BOOTSEL](boot.stl) and one reset plunger | Flat visible ends down. Use 0.1 mm layers near the tips to preserve their lengths. |
| [Light pipe](pipe.stl) | Clear material. The flange and angled stem may need support. Polish both ends. |

### Prusa XL projects

Open the 3MF as a project in PrusaSlicer. Keep the supplied orientations,
variable layer heights and tool assignments.

| Tool | Part | Filament |
| --- | --- | --- |
| 1 | Lid | Ivory PLA |
| 2 | Bottom tray | Prusament PLA Galaxy Black |
| 3 | BOOTSEL and reset buttons | AzureFilm PLA Neon Red |
| 4 | Light pipe | Clear PLA |

The projects use the Prusament PLA preset for all tools. Check the preset
against the filament loaded in each tool before slicing. The pipe prints
directly into the lid, so skip the separate pipe and adhesive.

| Project | Estimated time | PLA |
| --- | ---: | ---: |
| [Six-piece test plate](test-plate-XL.3mf) | 35 min | 7.5 g |
| [Open fit frames](frames-XL.3mf) | 1 h 10 min | 21.8 g |
| [Complete enclosure](enclosure-XL.3mf) | 1 h 40 min | 39.0 g |
| [Tray and lid only](base-lid-XL.3mf) | 1 h 34 min | 37.8 g |
| [Both buttons](buttons-XL.3mf) | 2 min 25 s | 0.24 g |
| [Three reset lengths](reset-fit-XL.3mf) | 3 min | 0.3 g |

Estimates are from PrusaSlicer 2.9.7 with the five-tool Original Prusa XL
Input Shaper profile, 0.4 mm nozzles, 0.20 mm SPEED and Prusament PLA.

## Test prints

The fit has been checked in software. A physical test is still needed.
Print the [test plate](test-plate.stl) as supplied, or print either test
separately.

1. Sandwich the 1.6 mm spacer between the [two corners](fit-test.stl) and
   try an M3 × 8 mm socket head screw. Check that the spacer is held
   firmly and the boss stays intact. Increase `pilot_diameter` slightly
   if the screw binds.
2. Insert the buttons from the wide side of the [controls strip](controls-test.stl).
   One, two and three notches mark 0.15, 0.20 and 0.30 mm radial clearance.
   Both buttons should slide freely in the middle hole. Adjust
   `button_clearance` if another fit works better. Test the pipe in the
   small hole at the end.
3. For a full-size check, print the [tray frame](tray-frame.stl) and
   [lid frame](lid-frame.stl) as supplied. Fit the PCB and buttons, then
   check all three plugs and both switches. The frames leave the centre open.
4. For small variations around the 5.5 mm switch, the [reset test](reset-fit.stl)
   gives 2.8, 2.7 and 2.6 mm plungers from left to right. Use 0.1 mm layers
   above 2.4 mm. Try a shorter plunger if reset stays pressed.

## Assembly

![Ivory lid with two neon red buttons and LED light pipe alongside the Galaxy Black tray](parts.jpg)

[Exploded view with connectors](../assets/render-exploded.jpg) · [Blender render instructions](renders/README.md)

1. Disconnect power. Fit four 8 mm diameter × 2 mm adhesive feet into the
   tray recesses. Lower the board onto all four bosses with USB facing the
   recess. There is 4.65 mm under the PCB for trimmed leads.
2. Check that the heatsink clears the window. For the separate light pipe,
   insert the straight tip from inside the lid. Point the angled end towards
   the LED, 0.85 mm towards USB and 0.40 mm towards the rear. Secure the
   flange with clear adhesive after checking alignment.
3. With the lid face down, drop BOOTSEL into the hole beside the LED and
   reset into the hole near the front corner. The narrow stems face the
   switches. Bring the tray and seated board to the lid.
4. Fit four **M3 × 8 mm** socket head screws (5.8 × 3 mm heads). Tighten
   gently in diagonal pairs and check that both buttons click and release.
   Longer screws can damage the tray floor. After removing the screws,
   use the notch in the front seam to lift the lid.

## OpenSCAD

The [source](p2000t-vga-enclosure.scad) is self-contained. Select `assembled` or
`exploded` to see the simplified hardware. Render `fitcheck` with F6.
An empty result indicates no interference in the checked geometry.
The origin is under the Pico centre, at KiCad (153.67, 82.55) mm, with
Z = 0 on the adapter PCB underside and +Y towards USB.

The shell measures 88.566 × 74.98 × 15.6 mm including grips, excluding
feet, controls and sockets. Mounting pitch is 75.946 × 60.96 mm. The
1.6 mm PCB has 0.10 mm edge clearance at the guides. The screw seats give
4 mm insertion into 2.5 mm pilots and 0.65 mm clearance to the floor.

Set `reset_above_pcb` to the measured SW1 height for a custom reset button.
`boot_height` is measured from the **underside** of the adapter PCB and
defaults to 5.10 mm. Nominal free play is 0.15 mm. Both the `reset-4.3`
and `reset-fit` exports use fixed switch heights or plunger lengths.

Regenerate the STLs from this directory with OpenSCAD 2021.01 or later.

```sh
for part in bottom top boot reset reset-4.3 reset-fit pipe pipe-xl pipe-test-xl \
            fit-test controls-test test-plate tray-frame lid-frame; do
    openscad --export-format binstl -D "part=\"$part\"" -o "$part.stl" p2000t-vga-enclosure.scad
done
```

Update the 3MF meshes separately after design changes. Load [pipe-xl.stl](pipe-xl.stl)
with the lid as a multipart object before rotating both 180° about X.
For the pre-oriented lid frame, rotate only the pipe and translate it
+9.1 mm in Z. [pipe-test-xl.stl](pipe-test-xl.stl) matches the test plate
directly. Keep the clear volume at four perimeters and 100% rectilinear infill.

[Enclosure licence](LICENSE.md)
