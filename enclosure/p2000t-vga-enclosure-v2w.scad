// SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
// SPDX-License-Identifier: CERN-OHL-S-2.0
//
// P2000T v2w, derived from p2000t-vga-enclosure-original.scad.
// Flush-mounted RP2040 Pico W. Dimensions in mm, USB along +Y.
// See v2w.md for assembly, fasteners and the official PicoW.stp model.

/* [Render] */
part = "assembly"; // [assembly, bottom, top, exploded, fitcheck]
$fn = 64;

/* [Tray] */
wall_offset = 3.0;     // PCB outline -> outside of tray
cavity_clr = 0.2;      // PCB outline -> inside of tray
floor_t = 2.0;
tray_h = 11.4;         // v2 + 2 mm, M3x10
boss_h = 1.6;          // above the floor
boss_top_r = 2.35;     // flat top of the domed boss
boss_fillet = 3.0;     // dome radius
hole_d = 2.7;          // pilot hole for the screws
hole_depth = 2.2;      // blind hole depth in the bosses
usb_cut_z = 4.4;       // bottom of the USB opening in the notch wall
port_cut_z = 5.0;      // bottom of the VGA/DIN openings in the side walls
vga_gap = [-9.984, 23.290];  // y extent of the VGA opening
din_gap = [2.79, 24.99];   // y extent of the DIN opening

/* [Top plate] */
plate_clr = 0;      // PCB outline -> edge of the plate
plate_t = 1.5;
pcb_t = 1.6;           // PCB thickness
// standoff foot rests on the PCB top, so the plate sits flush with the walls
standoff_z = floor_t + boss_h + pcb_t;
standoff_r = 5.0;
standoff_fillet = 2.0;
clearance_d = 3.3;    // M3 clearance through plate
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
holes = [[-37.973, -30.48], [37.973, -30.48], [-37.973, 30.48], [37.973, 30.48]];
pico = [-0.127, 0];    // Raspberry Pi Pico centre

// PicoW.stp uses the lower left of the board as XY origin.
// Its bottom face sits 0.9607 below its component datum.
led_win = [[-5.705, 20.695], 2.4];
boot_win = [[-3.5, 13.5], [6, 7]];
rp_win = [[0, 1.55], [11, 11]]; // 9 mm square heatsink
sw_win = [[25.375, -26.67], [8, 8]];
// Keep the full plate thickness over the antenna. Check the air gap below it.
antenna_air = 3.5;
eps = 0.01;
plate_z = tray_h - plate_t;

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
        // USB plug entry, open through the back edge of the plate.
        translate([pico[0] - 6, 23.5, 0]) cube([12, 12, tray_h + 1]);
        // windows
        round_window(pico + led_win[0], led_win[1], plate_z, led_chamfer);
        window(pico + boot_win[0], boot_win[1], plate_z, win_chamfer);
        window(pico + rp_win[0], rp_win[1], plate_z, win_chamfer);
        window(sw_win[0], sw_win[1], plate_z - 1, win_chamfer);
        // screw holes with a rounded entry
        for (h = holes) translate(h) {
            r = clearance_d / 2;
            z = tray_h - hole_fillet;
            rotate_extrude() polygon(concat(
                [[0, 0], [r, 0]],
                [for (a = [180 : -90 / 16 : 90])
                    [r + hole_fillet * (1 + cos(a)), z + hole_fillet * sin(a)]],
                [[r + hole_fillet, tray_h + 1], [0, tray_h + 1]]
            ));
        }
    }
}

// Conservative envelopes for the W, controls and connector bodies.
// The carrier and module are shown in their installed positions.
module hardware(contact = 0) {
    color("seagreen") translate([0, 0, floor_t + boss_h + contact])
        linear_extrude(pcb_t - 2 * contact) difference() {
            board2d();
            for(h = holes) translate(h) circle(d = 3.3);
        }
    translate([0, 0, standoff_z]) {
        translate(pico) {
            color("green") translate([-10.5, -25.5, 0]) cube([21, 51, 0.961]);
            translate([0, 0, 0.961]) {
                color("silver") translate([-6, -17.3, 0]) cube([12, 10, 1.7]);
                color("silver") translate([-4, 20.77, 0]) cube([8, 6.08, 2.695]);
                color("ivory") translate([-5.1, 11.375, 0]) cube([3.2, 4.25, 2.5]);
                color("lime") translate(led_win[0]) cylinder(d=1.8, h=0.68);
                color("black") translate([-3.5, -1.95, 0]) cube([7, 7, 0.95]);
                color("slategray") translate([-4.5, -2.95, 0.95]) cube([9, 9, 5]);
            }
        }
        color("silver") translate([-42.037, -8.752, 0]) cube([17, 30.81, 12.58]);
        color("dimgray") translate([22.329, 3.29, 0]) cube([19, 21.2, 20.5]);
        color("black") translate([22.375, -29.67, 0]) cube([6, 6, 4.3]);
    }
}

if (part == "bottom") bottom();
else if (part == "top") translate([0, 0, tray_h]) rotate([180, 0, 0]) top();
else if (part == "assembly" || part == "exploded") {
    lift = part == "exploded" ? 22 : 0;
    color("wheat") translate([0, 0, -lift]) bottom();
    hardware();
    color("ivory") translate([0, 0, lift]) top();
}
else if (part == "fitcheck") {
    // Successful render is empty. Exclude intended board/boss face contact.
    intersection() { bottom(); top(); }
    intersection() { union() { bottom(); top(); } hardware(eps); }
    intersection() {
        top();
        translate([pico[0]-7.1, -26, standoff_z + 0.974])
            cube([14.2, 9, antenna_air]);
    }
}
