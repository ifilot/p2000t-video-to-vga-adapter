// SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
// SPDX-License-Identifier: CERN-OHL-S-2.0
//
// P2000T video-to-VGA adapter -- parametric enclosure
//
// A closed two-part case for the adapter PCB, styled after the Philips P2000T:
// a light-grey base band and a dark lid with the P2000T's ribbed rear grille,
// a badge plate and a separate P2000T-style keycap for the RESET button.
//
//   * base : light tray that carries the PCB on four standoffs; prints upright.
//   * lid  : dark cover that encloses the VGA/DIN connectors; prints upside down
//            (flat top on the bed), no supports needed.
//   * key  : RESET keycap, drops into the lid before closing; prints cap-down.
//
// Assembly: put the lid upside down on the table, drop the keycap into its hole,
// lay the PCB in (components down), put the base on top and fasten with four
// M3x10 screws from below into M3 heat-set inserts in the lid bosses.
//
// Coordinates: origin at the PCB centre, PCB bottom face at z = 0,
// +x towards the DIN socket, +y towards the back (Pico USB notch).
// All PCB positions are taken from pcb/p2000t-video-to-vga-adapter.kicad_pcb.

/* [Render] */
part = "assembly"; // [assembly, exploded, base, lid, key, fitcheck]
show_pcb = true;   // mock PCB + connectors in assembly views
$fn = 48;

/* [Connector dimensions -- verify against your parts] */
// SDF-60J DIN socket body height above PCB top
din_h = 20.5;
// Amphenol ICD15S13E4GV00LF flange height
vga_flange_h = 12.58;
// flange bottom relative to PCB top (negative if it hangs below the PCB top)
vga_flange_z0 = 0;
// Pico micro-USB: face position (y) and centre height above main PCB top
usb_face_y = 26.8;
usb_center_h = 2.35;
// USB plug overmold opening (width, height)
usb_open = [13.0, 9.5];
// 6x6 tact switch (SW1): actuator top above PCB top
sw_h = 5.0;
// optional: fit vertical test headers J2/J3/J4 in the mock
show_headers = true;

/* [Enclosure] */
clr = 0.4;          // PCB edge to inner wall
wall = 2.4;         // side wall thickness
floor_t = 2.0;      // base floor
under = 3.5;        // space under the PCB (THT leads)
top_t = 2.0;        // lid top skin
headroom = 1.0;     // above the tallest part (DIN socket)
lip_t = 1.2;        // base alignment lip thickness
lip_h = 2.0;        // base alignment lip height
lip_clr = 0.15;     // lip to lid skirt gap
front_bevel = 5;    // 45 deg bevel on the lid's front top edge
edge_ch = 1.0;      // small chamfer on the lid's other top edges
seam_ch = 0.6;      // shadow-line chamfer at the base/lid seam
grille = true;      // P2000T rib grille on the rear of the lid
labels = true;      // engraved port labels and badge

/* [Fasteners] */
use_inserts = true; // true: M3 heat-set inserts, false: self-tapping M3
insert_d = 4.1;
insert_depth = 6.0;
screw_d = 3.4;
head_d = 6.4;
head_depth = 3.0;
boss_r = 3.4;
feet = true;        // recesses for 10 mm rubber bumpers
foot_d = 10.4;

// ---------------------------------------------------------------------------
// PCB geometry (from KiCad, board centre = origin, y flipped so +y = back)
board_hw = 41.783;          // half width  (83.566 mm)
board_hd = 34.290;          // half depth  (68.58 mm)
board_r = 3.0;
notch_x = [-11.557, 11.303];
notch_y0 = 26.035;          // notch floor (board edge) at the back
pcb_t = 1.6;
holes = [[-37.973, -30.48], [37.973, -30.48], [-37.973, 30.48], [37.973, 30.48]];

vga_face_x = -42.037;       // front of the VGA flange
vga_y = 6.653;              // VGA centre line
vga_flange_w = 30.81;
din_face_x = 41.329;        // front face of the DIN socket
din_y = [3.54, 24.24];      // DIN body extent
din_w = 20.7;
pico_c = [-0.127, 0];
led_xy = [-5.95, 20.65];    // Pico LED (GP25)
boot_xy = [-3.70, 13.35];   // Pico BOOTSEL
sw_xy = [25.273, -26.67];   // SW1 RESET

// ---------------------------------------------------------------------------
// Derived levels
z_pcb = pcb_t;                          // PCB top = parting plane
z0 = -under - floor_t;                  // base bottom
z_floor = -under;                       // base floor top
z_ceil = z_pcb + din_h + headroom;      // lid ceiling
z_top = z_ceil + top_t;                 // lid top surface

cav = [board_hw + clr, board_hd + clr]; // inner cavity half sizes
cav_r = board_r + clr;
out = cav + [wall, wall];
out_r = cav_r + wall;

eps = 0.01;

// ---------------------------------------------------------------------------
// 2D helpers
module rrect(h, r) { offset(r = r) square(2 * (h - [r, r]), center = true); }
module cav2d(grow = 0) { rrect(cav + [grow, grow], cav_r + grow); }
module out2d(grow = 0) { rrect(out + [grow, grow], out_r + grow); }

// thin horizontal slab of a 2D shape at height z
module slab(z) { translate([0, 0, z]) linear_extrude(eps) children(); }

// prism with chamfered bottom (cb) and top (ct) edges, built as a convex hull
module chamfer_prism(za, zb, cb, ct) {
    hull() {
        slab(za) offset(delta = -cb) children();
        slab(za + cb) children();
        slab(zb - ct - eps) children();
        slab(zb - eps) offset(delta = -ct) children();
    }
}

// rounded rectangle in the YZ plane, extruded along x
module yz_rrect(x0, x1, yc, zc, w, h, r) {
    translate([x0, yc, zc]) rotate([90, 0, 90])
        linear_extrude(x1 - x0) offset(r = r) square([w - 2 * r, h - 2 * r], center = true);
}
// rounded rectangle in the XZ plane, extruded along y
module xz_rrect(y0, y1, xc, zc, w, h, r) {
    translate([xc, y1, zc]) rotate([90, 0, 0])
        linear_extrude(y1 - y0) offset(r = r) square([w - 2 * r, h - 2 * r], center = true);
}

// ---------------------------------------------------------------------------
// Port openings, shared by base and lid
vga_open_w = vga_flange_w + 1.6;
vga_open_z1 = z_pcb + vga_flange_z0 + vga_flange_h + 0.6;
din_open_w = din_w + 1.0;
din_open_z1 = z_pcb + din_h + 0.5;
usb_zc = z_pcb + usb_center_h;

vga_open_z0 = min(z_pcb, z_pcb + vga_flange_z0 - 0.3) - eps;

module clip_above(z) {
    intersection() { children(); translate([-200, -200, z]) cube(400); }
}

// VGA: U-shaped recess around the flange, open towards the parting plane.
// The cutters reach 2 mm below their real bottom so the U has square lower
// corners; port_cutters() clips them.
module vga_cut() {
    vz0 = vga_open_z0;
    yz_rrect(-out[0] - 1, -cav[0] + 0.6, vga_y, (vz0 + vga_open_z1) / 2 - 1,
             vga_open_w, vga_open_z1 - vz0 + 2, 1.5);
    // outside flare
    hull() {
        yz_rrect(-out[0] + 0.8, -out[0] + 0.81, vga_y, (vz0 + vga_open_z1) / 2 - 1,
                 vga_open_w, vga_open_z1 - vz0 + 2, 1.5);
        yz_rrect(-out[0] - 1, -out[0], vga_y, (vz0 + vga_open_z1) / 2 - 1,
                 vga_open_w + 3.6, vga_open_z1 - vz0 + 2 + 3.6, 3.3);
    }
}

module port_cutters() {
    clip_above(vga_open_z0) vga_cut();
    clip_above(z_pcb - eps) din_cut();
    usb_cut();
}

// DIN: U-shaped recess in front of the socket face
module din_cut() {
    dyc = (din_y[0] + din_y[1]) / 2;
    yz_rrect(din_face_x - 0.3, out[0] + 1, dyc, (z_pcb + din_open_z1) / 2 - 1,
             din_open_w, din_open_z1 - z_pcb + 2, 5);
    hull() {
        yz_rrect(out[0] - 0.81, out[0] - 0.8, dyc, (z_pcb + din_open_z1) / 2 - 1,
                 din_open_w, din_open_z1 - z_pcb + 2, 5);
        yz_rrect(out[0], out[0] + 1, dyc, (z_pcb + din_open_z1) / 2 - 1,
                 din_open_w + 3.6, din_open_z1 - z_pcb + 2 + 3.6, 6.8);
    }
}

// USB: rectangular bay through the flat back wall
module usb_cut() {
    xz_rrect(usb_face_y - 0.3, out[1] + 1, pico_c[0], usb_zc, usb_open[0], usb_open[1], 2);
    hull() {
        xz_rrect(out[1] - 0.81, out[1] - 0.8, pico_c[0], usb_zc, usb_open[0], usb_open[1], 2);
        xz_rrect(out[1], out[1] + 1, pico_c[0], usb_zc, usb_open[0] + 3.6, usb_open[1] + 3.6, 3.8);
    }
}

// guide sleeve around the USB bay (sits in the PCB notch)
sleeve_t = 1.2;
module usb_sleeve(zlo, zhi) {
    sw = usb_open[0] + 2 * sleeve_t;
    difference() {
    intersection() {
        translate([pico_c[0] - sw / 2, usb_face_y - 0.3, zlo])
            cube([sw, cav[1] - usb_face_y + 0.3 + eps, zhi - zlo]);
        // stay inside the PCB notch
        translate([notch_x[0] + 0.4, notch_y0 + 0.3, zlo - 1])
            cube([notch_x[1] - notch_x[0] - 0.8, 20, zhi - zlo + 2]);
    }
    // hollow above the top wall: side walls carry the top wall as a short
    // bridge when the lid prints upside down
    translate([pico_c[0] - usb_open[0] / 2, usb_face_y - 1, usb_zc + usb_open[1] / 2 + sleeve_t])
        cube([usb_open[0], cav[1], 40]);
    }
}

// ---------------------------------------------------------------------------
// BASE
module base() {
    difference() {
        union() {
            difference() {
                union() {
                    chamfer_prism(z0, z_pcb, 0.8, seam_ch) out2d();
                    // alignment lip
                    translate([0, 0, z_pcb - eps]) linear_extrude(lip_h + eps)
                        difference() { cav2d(lip_t); cav2d(); }
                }
                translate([0, 0, z_floor]) linear_extrude(20) cav2d();
            }
            // PCB standoffs, merged into the corners
            for (h = holes) intersection() {
                translate([0, 0, z_floor - eps]) linear_extrude(-z_floor + eps) cav2d();
                hull() {
                    translate([h[0], h[1], z_floor - eps]) cylinder(r = boss_r, h = -z_floor + eps);
                    translate([sign(h[0]) * cav[0] - (h[0] > 0 ? 1 : 0), sign(h[1]) * cav[1] - (h[1] > 0 ? 1 : 0), z_floor - eps])
                        cube([1, 1, -z_floor + eps]);
                }
            }
            // lower half of the USB guide sleeve
            usb_sleeve(z_floor - eps, z_pcb);
        }
        // ports (only above the parting plane except where they dip below)
        port_cutters();
        // screw holes: through-hole and counterbore from below
        for (h = holes) {
            translate([h[0], h[1], z0 - 1]) cylinder(d = screw_d, h = 20);
            translate([h[0], h[1], z0 - 1]) cylinder(d = head_d, h = head_depth + 1);
        }
        // rubber feet
        if (feet) for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * 29, sy * 25, z0 - 1]) cylinder(d = foot_d, h = 1 + 0.8);
        // underside label (mirrored so it reads from below)
        if (labels) translate([0, 0, z0 - 1]) linear_extrude(1 + 0.6) mirror([1, 0, 0]) {
            translate([0, 6]) text("P2000T VIDEO \u2192 VGA", size = 4.2, font = "Liberation Sans:style=Bold",
                                   halign = "center", valign = "center");
            translate([0, -1]) text("github.com/ifilot/p2000t-video-to-vga-adapter", size = 2.4,
                                    font = "Liberation Sans", halign = "center", valign = "center");
            translate([0, -6]) text("CERN-OHL-S-2.0", size = 2.4, font = "Liberation Sans",
                                    halign = "center", valign = "center");
        }
    }
}

// ---------------------------------------------------------------------------
// LID
// keycap geometry
key_cap = 7.2;        // visible cap
key_hole = 7.8;       // hole in the lid
key_collar = 9.6;     // retaining collar under the lid skin
key_collar_t = 1.2;
key_proud = 1.8;      // cap height above the lid surface
key_stem_d = 3.6;
key_gap = 0.5;        // collar to ceiling gap when resting on the switch

module front_bevel_cut(drop) {
    s = front_bevel * sqrt(2);
    translate([0, -out[1], z_top - drop]) rotate([45, 0, 0]) cube([200, s, s], center = true);
}

module lid_outer() {
    difference() {
        chamfer_prism(z_pcb, z_top, seam_ch, edge_ch) out2d();
        front_bevel_cut(0);
    }
}

module lid_inner() {
    difference() {
        translate([0, 0, z_pcb - 1]) linear_extrude(z_ceil - z_pcb + 1) cav2d();
        front_bevel_cut(top_t * sqrt(2));
    }
}

// rib grille field (P2000T rear top vents), with an island for LED/BOOT
grille_y = [5.0, 32.0];
grille_pitch = 3.0;
grille_w = 1.4;
grille_depth = 0.8;
island = [[-15.5, 8.5], [2.0, 25.5]]; // [min, max] around LED + BOOT

module grille2d() {
    n = floor((grille_y[1] - grille_y[0]) / grille_pitch);
    difference() {
        for (i = [0 : n]) {
            yc = grille_y[0] + i * grille_pitch;
            hull() {
                translate([-36, yc]) circle(d = grille_w);
                translate([36, yc]) circle(d = grille_w);
            }
        }
        translate(island[0] - [1.6, 1.6])
            offset(r = 2) offset(delta = -2) square(island[1] - island[0] + [3.2, 3.2]);
    }
}

module lid() {
    difference() {
        union() {
            difference() {
                lid_outer();
                lid_inner();
                // skirt rebate for the base lip
                translate([0, 0, z_pcb - 1]) linear_extrude(lip_h + lip_clr + 1) cav2d(lip_t + lip_clr);
            }
            intersection() {
                lid_inner();
                union() {
                    // screw bosses, merged into the corners
                    for (h = holes) hull() {
                        translate([h[0], h[1], z_pcb]) cylinder(r = boss_r, h = 40);
                        translate([sign(h[0]) * cav[0] - (h[0] > 0 ? 1 : 0), sign(h[1]) * cav[1] - (h[1] > 0 ? 1 : 0), z_pcb])
                            cube([1, 1, 40]);
                    }
                    // LED light-pipe tube (fits 1.75 mm clear filament)
                    translate([led_xy[0], led_xy[1], z_pcb + 4.2]) cylinder(d = 4.0, h = 40);
                    // BOOTSEL pin guide
                    translate([boot_xy[0], boot_xy[1], z_pcb + 4.0]) cylinder(d = 5.0, h = 40);
                    // upper half of the USB guide sleeve; walls run up to the
                    // ceiling so the lid prints upside down without supports
                    usb_sleeve(z_pcb + 0.1, z_ceil + eps);
                }
            }
        }
        port_cutters();

        // screw holes
        for (h = holes) {
            if (use_inserts) {
                translate([h[0], h[1], z_pcb - 1]) cylinder(d = insert_d, h = insert_depth + 1);
                translate([h[0], h[1], z_pcb - 1]) cylinder(d1 = insert_d + 1.2, d2 = insert_d, h = 1.6);
                translate([h[0], h[1], z_pcb]) cylinder(d = 2.8, h = insert_depth + 4);
            } else {
                translate([h[0], h[1], z_pcb - 1]) cylinder(d = 2.6, h = 11);
            }
        }

        // LED window and BOOTSEL pin hole
        translate([led_xy[0], led_xy[1], z_pcb]) cylinder(d = 1.9, h = 40);
        translate([led_xy[0], led_xy[1], z_top - 0.4]) cylinder(d1 = 1.9, d2 = 2.9, h = 0.4 + eps);
        translate([boot_xy[0], boot_xy[1], z_pcb]) cylinder(d = 2.4, h = 40);
        translate([boot_xy[0], boot_xy[1], z_top - 0.6]) cylinder(d1 = 2.4, d2 = 3.6, h = 0.6 + eps);

        // RESET key hole and collar pocket
        translate([sw_xy[0], sw_xy[1], z_pcb])
            linear_extrude(40) offset(r = 0.8) square(key_hole - 1.6, center = true);

        // P2000T rib grille
        if (grille) translate([0, 0, z_top - grille_depth]) linear_extrude(1) grille2d();

        if (labels) {
            // badge plate outline + text on the front of the lid
            translate([0, 0, z_top - 0.6]) linear_extrude(1) {
                translate([-12.5, -19]) difference() {
                    offset(r = 2) square([48, 21], center = true);
                    offset(r = 1.4) square([48, 21], center = true);
                }
                translate([-12.5, -16.2]) text("P2000T", size = 9, font = "Liberation Sans:style=Bold Italic",
                                              halign = "center", valign = "center", spacing = 1.05);
                translate([-12.5, -25.2]) text("VIDEO \u2192 VGA", size = 3.4, font = "Liberation Sans:style=Bold",
                                              halign = "center", valign = "center", spacing = 1.2);
                translate([sw_xy[0], sw_xy[1] + key_hole / 2 + 2.8])
                    text("RESET", size = 2.6, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
                translate([boot_xy[0] - 2.8, boot_xy[1]])
                    text("BOOT", size = 2.0, font = "Liberation Sans:style=Bold", halign = "right", valign = "center");
                translate([led_xy[0] - 2.6, led_xy[1]])
                    text("ON", size = 2.0, font = "Liberation Sans:style=Bold", halign = "right", valign = "center");
            }
            // port labels on the walls
            translate([-out[0] + 0.5, vga_y, (vga_open_z1 + z_top) / 2]) rotate([90, 0, -90])
                linear_extrude(1) text("VGA", size = 4, font = "Liberation Sans:style=Bold",
                                       halign = "center", valign = "center");
            translate([out[0] - 0.5, -14, (z_pcb + z_top) / 2]) rotate([90, 0, 90])
                linear_extrude(1) text("P2000T \u2192", size = 3.6, font = "Liberation Sans:style=Bold",
                                       halign = "center", valign = "center");
            translate([pico_c[0], out[1] - 0.5, usb_zc + usb_open[1] / 2 + 6]) rotate([90, 0, 180])
                linear_extrude(1) text("USB", size = 3.6, font = "Liberation Sans:style=Bold",
                                       halign = "center", valign = "center");
        }
    }
}

// ---------------------------------------------------------------------------
// RESET keycap (modelled in its installed position)
key_z0 = z_pcb + sw_h;                         // stem tip rests on the switch
key_collar_z = z_ceil - key_gap - key_collar_t;
key_top = z_top + key_proud;

module key() {
    translate([sw_xy[0], sw_xy[1], 0]) {
        // stem
        translate([0, 0, key_z0]) cylinder(d = key_stem_d, h = key_collar_z - key_z0 + eps);
        // collar
        translate([0, 0, key_collar_z]) linear_extrude(key_collar_t)
            offset(r = 0.6) square(key_collar - 1.2, center = true);
        // cap with chamfered top
        hull() {
            translate([0, 0, key_collar_z + key_collar_t - eps]) linear_extrude(key_top - key_collar_z - key_collar_t - 0.6)
                offset(r = 0.6) square(key_cap - 1.2, center = true);
            translate([0, 0, key_top - eps]) linear_extrude(eps)
                offset(r = 0.6) square(key_cap - 2.4, center = true);
        }
    }
}

// ---------------------------------------------------------------------------
// Mock PCB with the parts that matter for the enclosure
module pcb_outline2d() {
    difference() {
        rrect([board_hw, board_hd], board_r);
        translate([notch_x[0], notch_y0]) square([notch_x[1] - notch_x[0], 20]);
    }
}

module pcb_mock() {
    color("darkgreen") linear_extrude(pcb_t) difference() {
        pcb_outline2d();
        for (h = holes) translate(h) circle(d = 3.2);
    }
    // Raspberry Pi Pico (castellated, flush) + micro-USB
    color("green") translate([pico_c[0] - 10.5, -25.5, z_pcb]) cube([21, 51, 1]);
    color("silver") translate([pico_c[0] - 3.75, usb_face_y - 5.3, z_pcb + 1]) cube([7.5, 5.3, 2.7]);
    color("white") translate([boot_xy[0] - 1.75, boot_xy[1] - 2, z_pcb + 1]) cube([3.5, 4, 1.8]);
    color("black") translate([-3.5, -3.5, z_pcb + 1]) cube([7, 7, 0.9]);
    // VGA (DE-15) right angle
    color("silver") {
        translate([vga_face_x, vga_y - vga_flange_w / 2, z_pcb + vga_flange_z0]) cube([1, vga_flange_w, vga_flange_h]);
        translate([vga_face_x - 6, vga_y - 8.5, z_pcb + vga_flange_z0 + 2.1]) cube([6, 17, 8.4]);
        for (s = [-1, 1]) translate([vga_face_x - 6, vga_y + s * 12.495, z_pcb + vga_flange_z0 + 6.3])
            rotate([0, 90, 0]) cylinder(d = 5.4, h = 6, $fn = 6);
    }
    color("dimgray") translate([vga_face_x + 1, vga_y - 13, z_pcb]) cube([15, 26, 11]);
    // DIN-6 socket
    color("dimgray") difference() {
        translate([din_face_x - 20, din_y[0], z_pcb]) cube([20, din_w, din_h]);
        translate([din_face_x - 12, (din_y[0] + din_y[1]) / 2, z_pcb + din_h / 2]) rotate([0, 90, 0])
            cylinder(d = 15.4, h = 13);
    }
    // SW1
    color("black") translate([sw_xy[0] - 3, sw_xy[1] - 3, z_pcb]) cube([6, 6, 3.5]);
    color("darkred") translate([sw_xy[0], sw_xy[1], z_pcb]) cylinder(d = 3.5, h = sw_h);
    // test headers
    if (show_headers) color("black") {
        translate([-30.86 - 1.27, -22.86 - 1.27, z_pcb]) cube([6 * 2.54, 2.54, 2.5]);
        translate([16.383 - 1.27, 8.89 - 1.27, z_pcb]) cube([2.54, 5 * 2.54, 2.5]);
        translate([16.383 - 1.27, -26.67 - 1.27, z_pcb]) cube([2.54, 5 * 2.54, 2.5]);
    }
    if (show_headers) color("gold") {
        for (i = [0 : 5]) translate([-30.86 + i * 2.54 - 0.32, -22.86 - 0.32, z_pcb]) cube([0.64, 0.64, 8.5]);
        for (i = [0 : 4]) translate([16.383 - 0.32, 19.05 - i * 2.54 - 0.32, z_pcb]) cube([0.64, 0.64, 8.5]);
        for (i = [0 : 4]) translate([16.383 - 0.32, -26.67 + i * 2.54 - 0.32, z_pcb]) cube([0.64, 0.64, 8.5]);
    }
}

// ---------------------------------------------------------------------------
// Print orientations
module base_print() { translate([0, 0, -z0]) base(); }
// turned over with a rotation: mirror() would print a mirror-image part
module lid_print() { translate([0, 0, z_top]) rotate([180, 0, 0]) lid(); }
module key_print() { translate([0, 0, key_top]) rotate([180, 0, 0]) translate([-sw_xy[0], -sw_xy[1], 0]) key(); }

lid_col = [0.20, 0.21, 0.23];
base_col = [0.80, 0.78, 0.72];
key_col = [0.88, 0.87, 0.83];

if (part == "base") base_print();
else if (part == "lid") lid_print();
else if (part == "key") key_print();
else if (part == "assembly") {
    color(base_col) base();
    color(lid_col) lid();
    color(key_col) key();
    if (show_pcb) pcb_mock();
}
else if (part == "exploded") {
    color(base_col) translate([0, 0, -18]) base();
    color(lid_col) translate([0, 0, 30]) lid();
    color(key_col) translate([0, 0, 42]) key();
    if (show_pcb) pcb_mock();
}
else if (part == "fitcheck") {
    // should render empty: any solid shown is a collision
    intersection() { union() { base(); lid(); } pcb_mock(); }
    intersection() { lid(); key(); }
    intersection() { base(); lid(); }
}
