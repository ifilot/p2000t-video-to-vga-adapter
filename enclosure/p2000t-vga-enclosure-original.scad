// SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
// SPDX-License-Identifier: CERN-OHL-S-2.0
//
// P2000T video-to-VGA adapter -- original tray + top-plate enclosure,
// rebuilt in OpenSCAD from bottom.stl / top.stl.
//
//   * bottom : 2.8 mm walled tray with four domed PCB bosses; the walls are
//              open above the PCB for the VGA flange, the DIN socket and the
//              Pico USB connector.
//   * top    : 1.5 mm plate that drops inside the tray walls and rests on the
//              PCB with four filleted standoffs. It clears the VGA and DIN
//              connectors, has a pocket over the Pico and windows for the
//              LED, BOOTSEL, RP2040 and the RESET button.
//
// Every outline is derived from the PCB edge (pcb/p2000t-video-to-vga-adapter.kicad_pcb):
//   tray outside  = PCB outline offset by 3.0 mm
//   tray cavity   = PCB outline offset by 0.2 mm
//   top plate     = PCB outline offset by 0.09 mm
//
// Coordinates: origin at the PCB centre, +y towards the back (USB notch),
// z = 0 at the underside of the tray.

/* [Render] */
part = "assembly"; // [assembly, bottom, top, compare]
$fn = 64;

/* [Tray] */
wall_offset = 3.0;     // PCB outline -> outside of tray
cavity_clr = 0.2;      // PCB outline -> inside of tray
floor_t = 2.0;
tray_h = 9.4;
boss_h = 1.6;          // above the floor
boss_top_r = 2.35;     // flat top of the domed boss
boss_fillet = 3.0;     // dome radius
hole_d = 2.7;          // pilot hole for the screws
hole_depth = 2.2;      // blind hole depth in the bosses
usb_cut_z = 4.4;       // bottom of the USB opening in the notch wall
port_cut_z = 5.4;      // bottom of the VGA/DIN openings in the side walls
vga_gap = [-9.984, 23.290];  // y extent of the VGA opening
din_gap = [3.490, 24.290];   // y extent of the DIN opening

/* [Top plate] */
plate_clr = 0.09;      // PCB outline -> edge of the plate
plate_t = 1.5;
pcb_t = 1.6;           // PCB thickness
// standoff foot rests on the PCB top, so the plate sits flush with the walls
standoff_z = floor_t + boss_h + pcb_t;
standoff_r = 5.0;
standoff_fillet = 2.0;
pocket_depth = 0.8;    // recess over the Pico in the underside of the plate
hole_fillet = 1.0;     // rounded screw-hole entry on top
win_chamfer = 0.5;
led_chamfer = 0.2;
vga_clear_x = -24.285; // plate edge next to the VGA connector
din_clear_x = 20.785;  // plate edge next to the DIN socket

// ---------------------------------------------------------------------------
// PCB
board_hw = 41.783;
board_hd = 34.290;
board_r = 3.0;
notch_x = [-11.557, 11.303];
notch_y0 = 26.035;
holes = [[-37.975, -30.48], [37.975, -30.48], [-37.975, 30.48], [37.975, 30.48]];
pico = [-0.125, 0];    // Raspberry Pi Pico centre

// Pico features, relative to the Pico centre: [centre, size]
// Micro-USB receptacle footprint at the height of the plate, measured from the
// official Raspberry Pi Pico 2 STEP model: a narrow rear tab, then the full-width
// shell running out past the board edge.
usb_tab   = [1.94, 20.72];  // half width, rear end (y)
usb_body  = [3.75, 21.20];  // half width, start of the full-width shell (y)
usb_clr = 0.6;              // clearance around the tab and at the rear of the shell
usb_side_clr = 0.85;        // clearance on the sides of the shell
usb_corner_r = 1.5;         // rounded rear corners of the slot (keeps the web to the LED)
led_win   = [[-5.70, 20.70], 1.8];   // round LED window: [centre, diameter]
boot_win  = [[-3.50, 13.50], [5.2, 6.25]];
rp_win    = [[ 0.00, -0.50], [11.0, 11.0]];
pico_size = [21, 51];
// RESET button window (absolute)
sw_win    = [[25.375, -26.67], [7.0, 7.0]];

eps = 0.01;
plate_z = tray_h - plate_t;

// ---------------------------------------------------------------------------
module board2d() {
    // round the concave notch corners, then the convex corners
    offset(r = -board_r) offset(delta = board_r)
    offset(r = board_r) offset(delta = -board_r)
    difference() {
        square([2 * board_hw, 2 * board_hd], center = true);
        translate([notch_x[0], notch_y0]) square([notch_x[1] - notch_x[0], board_hd]);
    }
}
module outer2d()  { offset(r = wall_offset) board2d(); }
module cavity2d() { offset(r = cavity_clr) board2d(); }
module plate2d()  { offset(r = plate_clr) board2d(); }

// ---------------------------------------------------------------------------
// BOTTOM
module boss() {
    zc = floor_t + boss_h - boss_fillet;   // dome centre height
    a0 = asin((floor_t - zc) / boss_fillet);
    rotate_extrude() polygon(concat(
        [[0, floor_t - eps]],
        [for (a = [a0 : (90 - a0) / 24 : 90]) [boss_top_r + boss_fillet * cos(a), zc + boss_fillet * sin(a)]],
        [[0, floor_t + boss_h]]
    ));
}

module bottom() {
    difference() {
        union() {
            difference() {
                linear_extrude(tray_h) outer2d();
                translate([0, 0, floor_t]) linear_extrude(tray_h) cavity2d();
            }
            for (h = holes) translate(h) boss();
        }
        for (h = holes)
            translate([h[0], h[1], floor_t + boss_h - hole_depth]) cylinder(d = hole_d, h = hole_depth + 1);
        // VGA (left) and DIN (right) openings
        translate([-board_hw - 10, vga_gap[0], port_cut_z]) cube([10.5, vga_gap[1] - vga_gap[0], tray_h]);
        translate([board_hw - 0.5, din_gap[0], port_cut_z]) cube([10.5, din_gap[1] - din_gap[0], tray_h]);
        // USB: the full width of the notch wall
        translate([notch_x[0] + wall_offset, notch_y0 - 6, usb_cut_z])
            cube([notch_x[1] - notch_x[0] - 2 * wall_offset, 20, tray_h]);
    }
}

// ---------------------------------------------------------------------------
// TOP PLATE
module standoff() {
    zc = standoff_z + standoff_fillet;
    rotate_extrude() polygon(concat(
        [[0, standoff_z]],
        [for (a = [-90 : 90 / 16 : 0]) [standoff_r - standoff_fillet + standoff_fillet * cos(a), zc + standoff_fillet * sin(a)]],
        [[standoff_r, plate_z + eps], [0, plate_z + eps]]
    ));
}

// rectangular window with a 45 degree chamfer on the top edge
module window(c, s, z0, ch) {
    translate([c[0], c[1], 0]) {
        translate([-s[0] / 2, -s[1] / 2, z0]) cube([s[0], s[1], tray_h - z0 + 1]);
        hull() {
            translate([-s[0] / 2, -s[1] / 2, tray_h - ch]) cube([s[0], s[1], eps]);
            translate([-s[0] / 2 - ch, -s[1] / 2 - ch, tray_h - eps]) cube([s[0] + 2 * ch, s[1] + 2 * ch, 1]);
        }
    }
}

// round window with a 45 degree chamfer on the top edge
module round_window(c, d, z0, ch) {
    translate([c[0], c[1], 0]) {
        translate([0, 0, z0]) cylinder(d = d, h = tray_h - z0 + 1);
        translate([0, 0, tray_h - ch]) cylinder(d1 = d, d2 = d + 2 * ch + 2, h = ch + 1);
    }
}

// slot over the micro-USB receptacle, open towards the board edge
module usb_slot() {
    hw = usb_body[0] + usb_side_clr;
    y0 = usb_body[1] - usb_clr;
    translate([pico[0], pico[1], 0]) linear_extrude(tray_h + 1) {
        // rear tab
        translate([-usb_tab[0] - usb_clr, usb_tab[1] - usb_clr])
            square([2 * (usb_tab[0] + usb_clr), usb_body[1] - usb_tab[1] + usb_clr + 1]);
        // shell, rounded at the rear and running out past the plate edge
        translate([-hw, y0]) offset(r = usb_corner_r) offset(delta = -usb_corner_r)
            square([2 * hw, 20]);
    }
}

module top() {
    difference() {
        union() {
            translate([0, 0, plate_z]) linear_extrude(plate_t) plate2d();
            intersection() {
                linear_extrude(tray_h) plate2d();
                for (h = holes) translate(h) standoff();
            }
        }
        // clear the VGA and DIN connectors (same spans as the tray openings)
        translate([vga_clear_x - 30, vga_gap[0], 0]) cube([30, vga_gap[1] - vga_gap[0], tray_h + 1]);
        translate([din_clear_x, din_gap[0], 0]) cube([30, din_gap[1] - din_gap[0], tray_h + 1]);
        // Pico pocket and USB slot
        translate([pico[0] - pico_size[0] / 2, pico[1] - pico_size[1] / 2, plate_z - eps])
            cube([pico_size[0], pico_size[1], pocket_depth + eps]);
        usb_slot();
        // windows
        round_window(pico + led_win[0], led_win[1], plate_z, led_chamfer);
        window(pico + boot_win[0], boot_win[1], plate_z, win_chamfer);
        window(pico + rp_win[0], rp_win[1], plate_z, win_chamfer);
        window(sw_win[0], sw_win[1], plate_z - 1, win_chamfer);
        // screw holes with a rounded entry
        for (h = holes) translate(h) {
            translate([0, 0, standoff_z - 1]) cylinder(d = hole_d, h = tray_h);
            rotate_extrude() difference() {
                translate([0, tray_h - hole_fillet]) square([hole_d / 2 + hole_fillet, hole_fillet + 1]);
                translate([hole_d / 2 + hole_fillet, tray_h - hole_fillet]) circle(r = hole_fillet);
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Original STLs in this coordinate frame (exported Y-up, x offset 0.125 mm)
module original(name) {
    translate([-0.125, 0, 3.49]) rotate([90, 0, 0]) import(name);
}

if (part == "bottom") bottom();
else if (part == "top") translate([0, 0, tray_h]) rotate([180, 0, 0]) top();   // plate on the bed (turned over, not mirrored)
else if (part == "assembly") {
    color([0.80, 0.78, 0.72]) bottom();
    color([0.20, 0.21, 0.23]) top();
}
else if (part == "compare") {
    // rebuilt parts in colour, original STLs as transparent ghosts
    color([0.80, 0.78, 0.72]) bottom();
    color([0.20, 0.21, 0.23]) top();
    %original("bottom.stl");
    %original("top.stl");
}
