// SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
// SPDX-License-Identifier: CERN-OHL-S-2.0
// P2000T video-to-VGA adapter enclosure v2.1. Adapted from the P2000M v2.1 case.
// Millimetres. Origin below A1 (KiCad 153.67, 82.55) on the PCB underside.
// +Y points to USB. The left edge is 0.254 mm closer to A1 than on the M.

/* [View] */
part = "assembled"; // [assembled, exploded, fitcheck, top, bottom, boot, reset, reset-4.3, reset-fit, pipe, pipe-xl, pipe-test-xl, feet, screw, fit-test, controls-test, test-plate, tray-frame, lid-frame]
separation = 32; // [20:1:100]
show_board = true;

/* [Print fit] */
pilot_diameter = 2.50;
guide_gap = 0.10; // [0.05:0.05:0.20]
button_clearance = 0.20; // [0.15:0.05:0.35]
heatsink_opening = 11; // [9:0.5:18]
boot_height = 5.10;  // top of unpressed switch above adapter PCB underside
reset_above_pcb = 5.50; // top of unpressed SW1 above the PCB top surface
free_play = 0.15;
foot_diameter = 8;
foot_height = 2;
foot_recess = 0.8;

/* [Hidden] */
tray_color = "#2a2a30";   // Prusament PLA Galaxy Black
button_color = "#ff162a"; // AzureFilm PLA Neon Red
$fn=48;
eps=0.02;
pcb=1.6;
reset_height=pcb+reset_above_pcb;
rim=6.6;
cap=6.8;
face=9.1;
floor_z=-6.5;
pilot_depth=4.65;
seat=4.0; // 8 mm under-head length gives 4 mm insertion
seam=0.55;
rp2350_xy=[0,-0.5]; // Pico 2 package centre, same as the P2000T v2 window
boot_xy=[-3.5,13.5];
reset_xy=[25.4,-26.67];
pipe_xy=[-6.55,20.30];
button_r=2.2;
flange_r=3.2;
flange_z=7.45;
cone_top=flange_z+flange_r-button_r;
flange_thickness=0.65;
button_z=9.95;
assert(pilot_diameter>0 && pilot_diameter<3);
assert(guide_gap>0 && guide_gap<=0.2 && button_clearance>0);
assert(foot_recess>0 && foot_recess<1.1 && foot_height>foot_recess);
assert(min(boot_height,reset_height)>0 && free_play>=0);

module at(p,z=0) { translate([p[0],p[1],z]) children(); }
module pads() {
    for(x=[-32,32],y=[-25,25]) translate([x,y]) children();
}

// Offsets are measured from the tray cavity, 0.20 mm outside Edge.Cuts.
// Only the two outside arcs differ between the left and right halves.
// Keep the recessed USB neck fixed while rounding the exposed edges.
left=-41.656;
right=41.910;
clearance=.20;
usb_y=26.035+clearance;
usb_half=4.75;

function arc(cx,cy,r,a,b,steps=16) =
    [for(i=[0:steps]) let(t=a+(b-a)*i/steps)
        [cx+r*cos(t),cy+r*sin(t)]];
function half_outline(width,d,neck) = concat(
    arc(width-3,-31.29,3+clearance+d,-90,0),
    arc(width-3, 31.29,3+clearance+d,0,90),
    arc(14.43,31.29,3+clearance+neck,90,180),
    arc(8.43,29.035,3-clearance-neck,0,-90)
);
function contour(d,neck) =
    let(west=half_outline(-left,d,neck))
    concat(half_outline(right,d,neck),
           [for(i=[len(west)-1:-1:0]) [-west[i][0],west[i][1]]]);

module shell_blank(d,low,high) {
    translate([0,0,low]) linear_extrude(high-low) polygon(contour(d,d));
}
module mounts() {
    for(x=[left+3.81,right-3.81],y=[-30.48,30.48])
        translate([x,y]) children();
}

// Match the VGA and DIN-6 openings of the P2000T v2w plate.
// Begin just below the top of the PCB and continue through the cap.
module side_ports(height) {
    for(p=[[-46,-24.158,-9.984,23.290],  // J5, centred at Y=6.653
           [20.912,46,2.790,24.990]])    // J1, centred at Y=13.890
        translate([p[0],p[2],pcb-.2])
            cube([p[1]-p[0],p[3]-p[2],height]);
}

module usb_mouth(height) {
    // 0.3 mm straight land and a 45 degree plug flare.
    hull() for(d=[0,2+eps])
        translate([-usb_half-d,usb_y+.3+d,pcb-d])
            cube([2*(usb_half+d),eps,height+d+eps]);
    translate([-usb_half,usb_y-eps,pcb])
        cube([2*usb_half,.3+2*eps,height+eps]);
}

// Preview only. M3 x 8 socket head, origin at the bearing face.
module screw() {
    difference() {
        rotate_extrude() polygon([[0,-8],[1.2,-8],[1.5,-7.7],[1.5,0],
            [2.8,0],[2.9,.1],[2.9,2.8],[2.7,3],[0,3]]);
        translate([0,0,1.5]) cylinder($fn=6,r=1.25/cos(30),h=1.5+eps);
    }
}

module skin(profile,neck) {
    n=len(contour(0,neck));
    last=n*(len(profile)-1);
    polyhedron(
        points=[for(layer=profile,p=contour(layer[1],neck)) [p[0],p[1],layer[0]]],
        faces=concat([[for(i=[0:n-1]) i]],
            [for(k=[0:len(profile)-2],i=[0:n-1])
                let(a=k*n+i,b=k*n+(i+1)%n) each [[a,a+n,b+n],[a,b+n,b]]],
            [[for(i=[n-1:-1:0]) last+i]]),convexity=12);
}

module panel(w,h,r,z,t) {
    translate([0,0,z]) linear_extrude(t)
        offset(r=r,$fn=24) square([w-2*r,h-2*r],center=true);
}
// Avoid coincident vertices at 45 degrees on the boss and tray corner.
module boss() {
    rotate_extrude($fn=60) polygon(concat([[0,-pilot_depth-eps],[5,-pilot_depth-eps]],
        arc(4.1,-.9,.9,0,90,10),[[0,0]]));
}
module rib() {
    // Wall at local X=0. The sloped lead-in ends below the lid skirt.
    reach=clearance-guide_gap;
    hull() {
        translate([-reach,-1.25,-pilot_depth-eps]) cube([reach+.3,2.5,pilot_depth+.8]);
        translate([0,-1.25,1.30]) cube([.3,2.5,.02]);
    }
}
module guides() {
    for(x=[-22,22],sign=[-1,1])
        translate([x,sign*34.49]) rotate([0,0,sign*90]) rib();
    for(y=[-22,-10]) translate([right+clearance,y]) rib();
    for(y=[-22,26]) translate([left-clearance,y]) rotate([0,0,180]) rib();
}
// Opposing grips flank the USB recess and front notch. Taper both
// ends into the wall at 45 degrees so the lower ends print unsupported.
module grips() {
    for (side=[-1,1], end=[-1,1], i=[0:5])
        translate([side*(16.5+2.8*i),end*(36.79-.2),0])
            hull() {
                cylinder(r=.9,h=7.6,center=true,$fn=24);
                cylinder(r=.1,h=9.2,center=true,$fn=24);
            }
}
module tray() {
    difference() {
        union() {
            difference() {
                skin(concat([for(a=[0:15:90]) [floor_z+1-cos(a),1.3+sin(a)]],
                    [[rim-1.1,2.3],[rim-.55,2.3-seam],[rim,2.3-seam]]),2.3);
                shell_blank(0,-pilot_depth,rim+eps);
            }
            mounts() boss();
            guides();
            grips();
        }
        mounts() translate([0,0,-pilot_depth]) cylinder(d=pilot_diameter,h=pilot_depth+eps);
        side_ports(rim);
        usb_mouth(5);
        // Tool access under the front lip, outside the skirt.
        translate([0,-34.85,rim]) rotate([90,0,0]) scale([1,0.42,1])
            cylinder(r=6,h=3);
        pads() translate([0,0,floor_z-eps])
            cylinder(d=foot_diameter+.5,h=foot_recess+eps);
    }
}
module feet() {
    pads() translate([0,0,floor_z+foot_recess-foot_height])
        cylinder(d=foot_diameter,h=foot_height);
}

module lid_blank() {
    skin(concat([[cap,1.95]],
        [for(a=[0:15:90]) [face-.85+.85*sin(a),1.10+.85*cos(a)]]),1.95);
    difference() {
        shell_blank(-.2,pcb,cap+eps);
        difference() {
            shell_blank(-2.2,pcb-eps,cap+2*eps);
            mounts() translate([0,0,pcb-2*eps]) cylinder(r=4.2,h=6);
        }
    }
}
module lid_bore() {
    translate([0,0,pcb-eps]) cylinder(d=3.4,h=seat-pcb+2*eps);
    translate([0,0,seat]) cylinder(d=6.4,h=face-seat+eps);
    translate([0,0,face-.4]) cylinder(d1=6.4,d2=7.2+2*eps,h=.4+eps);
}
module button_bore(gap=button_clearance) {
    // Keep the 45 degree stop at the same height for all three fits.
    r=button_r+gap;
    rotate_extrude() polygon([[0,cap-eps],[flange_r+gap,cap-eps],
        [flange_r+gap,flange_z],[flange_r,flange_z],[r,cone_top-gap],
        [r,face-.45],[r+.45+eps,face+eps],[0,face+eps]]);
}
module pipe_bore() {
    translate([0,0,cap-eps]) cylinder(d=2.4,h=face-cap+2*eps);
}
// Gravity takes up the free play. The switch spring returns the plunger.
// Model the flange against its stop for the maximum permitted height.
module plunger(height) {
    low=height+free_play;
    // Keep at least one 0.20 mm layer for the switch contact on short plungers.
    shoulder=max(flange_z-flange_thickness,low+.2);
    // End the taper early on very short plungers, keeping its seating line.
    stop=max(flange_z,shoulder+.1);
    radius=flange_r-(stop-flange_z);
    assert(radius>button_r+button_clearance, "Plunger too short for the lid seat");
    rotate_extrude() polygon([[0,low],[1.2,low],[1.2,shoulder],
        [radius,shoulder],[radius,stop],[button_r,cone_top],
        [button_r,button_z],[0,button_z]]);
}
// Clear second volume for the XL. Share the bore wall exactly from the
// build plate through the lid, then slope inward to the LED without a flange.
module pipe_xl() {
    at(pipe_xy,cap) cylinder(d=2.4,h=face-cap);
    hull() {
        at(pipe_xy,cap-.2) cylinder(d=2.4,h=.2);
        at([-5.7,20.7],3.55) cylinder(d=2,h=.1);
    }
}
module pipe() {
    // Slight dogleg keeps the visible tip clear of the unmodified USB slot.
    at(pipe_xy,6.12) cylinder(d=2,h=face-6.12+.05);
    at(pipe_xy,6.1) cylinder(d=3.4,h=.68);
    hull() {
        at([-5.7,20.7],3.55) cylinder(d=2,h=.1);
        at(pipe_xy,6.1) cylinder(d=2,h=.1);
    }
}
module lid() {
    difference() {
        lid_blank();
        side_ports(face);
        translate([-usb_half,usb_y-5.5,0]) cube([2*usb_half,20,face+eps]);
        usb_mouth(face-pcb);
        translate([-11.4,22,pcb-eps]) cube([22.8,3.75,1.7]);
        mounts() lid_bore();
        at(boot_xy) button_bore();
        at(reset_xy) button_bore();
        at(pipe_xy) pipe_bore();
        at(rp2350_xy) panel(heatsink_opening,heatsink_opening,1,cap-eps,face-cap+2*eps);
    }
}

module fit_test() {
    module corner() {
        intersection() {
            translate([-38.1,30.48]) children();
            translate([-6.5,-6.5,floor_z-eps]) cube([13,13,face-floor_z+2*eps]);
        }
    }
    translate([-15,0,-floor_z]) color(tray_color) corner() tray();
    translate([0,0,face]) rotate([180,0,0]) corner() lid();
    translate([13,0,0]) difference() {
        cylinder(d=7,h=pcb);
        translate([0,0,-eps]) cylinder(d=3.2,h=pcb+2*eps);
    }
}

// One, two and three edge notches identify the radial gap.
// Flip the lid sample and plungers to match their production print orientations.
module controls_test() {
    translate([0,0,face]) rotate([180,0,0]) difference() {
        panel(40,13,1,cap,face-cap);
        for(i=[0:2]) {
            x=-14+i*11;
            translate([x,0]) button_bore([.15,.20,.30][i]);
            for(j=[0:i]) translate([x+(j-i/2)*2.5,6.5,cap-eps])
                cylinder(r=.85,h=face-cap+2*eps);
        }
        translate([16,0]) pipe_bore();
    }
    for(i=[0:1]) translate([-6+i*12,12,button_z]) rotate([180,0,0])
        color(button_color) plunger(i==0 ? boot_height : reset_height);
}

// Keep the full-size mating surfaces and cut out the broad flat panels.
// The frame openings are through cuts so the parts still print flat.
module frame_cut(upper) {
    translate([0,0,floor_z-eps]) linear_extrude(face-floor_z+2*eps)
        difference() {
            offset(delta=upper ? -2.8 : -1.6) polygon(contour(0,0));
            mounts() circle(r=6);
            if (upper) {
                // Follow the same VGA and DIN-6 cuts as the production lid.
                offset(delta=3) projection() side_ports(face);
                // Retain a bridge over the USB end, LED and BOOTSEL.
                hull() {
                    at(boot_xy) circle(r=5.5);
                    at(pipe_xy) circle(r=4);
                    translate([-11,23]) square([22,5]);
                }
                at(reset_xy) circle(r=6);
            }
        }
}
module test_frame(upper) {
    translate([0,0,upper ? face : -floor_z]) rotate([upper ? 180 : 0,0,0])
        difference() {
            if (upper) lid(); else tray();
            frame_cut(upper);
        }
}

// Simplified component envelopes for a flush Pico 2. J2/J3/J4 unpopulated.
// Allow for the support faces touching the board in an intersection test.
module hardware(tolerance=0) {
    color("seagreen") translate([0,0,tolerance])
        linear_extrude(pcb-2*tolerance) difference() {
            polygon(contour(-clearance,-clearance));
            mounts() circle(d=3.2);
        }
    translate([0,0,pcb]) {
        // J5 and J1, from pcb/components/3dmodels/make_connector_models.py
        color("silver") translate([-41.91,-8.752,0]) cube([16,30.81,12.55]);
        color("silver") translate([-47.91,-1.497,2.325]) cube([6,16.3,7.9]);
        color("#343334") translate([22.456,3.29,0]) cube([19,21.2,19.5]);
        color("green") translate([-10.5,-25.5,0]) cube([21,51,1]);
        color("silver") translate([-4,20.72,1]) cube([8,6.13,2.7]);
        color("lime") translate([-5.7,20.7,1]) cylinder(d=1.8,h=.7);
        color("#28262b") at(rp2350_xy,1) translate([-3.5,-3.5,0]) cube([7,7,1]);
        color("silver") at(rp2350_xy,2) translate([-4.5,-4.5,0]) cube([9,9,5]);
        color("ivory") at(boot_xy,1) translate([-1.6,-2.125,0])
            cube([3.2,4.25,boot_height-pcb-1]);
        color("#343334") at(reset_xy) {
            translate([-3,-3,0]) cube([6,6,3.5]);
            cylinder(d=3.5,h=reset_above_pcb);
        }
    }
}

module fitcheck() {
    module controls() {
        // Move just off the tapered stops to exclude intentional face contact.
        at(boot_xy,-eps) plunger(boot_height);
        at(reset_xy,-eps) plunger(reset_height);
        pipe();
    }
    intersection() { tray(); lid(); }
    intersection() {
        hardware(eps);
        union() { tray(); lid(); controls(); pipe_xl(); }
    }
    intersection() { lid(); controls(); }
    intersection() { lid(); mounts() translate([0,0,seat+eps]) screw(); }
}

assembly=part=="assembled" || part=="exploded";
lift=part=="exploded" ? separation : 0;
if (part=="fitcheck") fitcheck();
if (assembly && show_board) translate([0,0,.25*lift]) hardware();
if (part=="top" || assembly) translate([0,0,lift]) color("#e6d6b7") lid();
if (part=="bottom" || assembly) color(tray_color) tray();
if (part=="fit-test") fit_test();
if (part=="controls-test") controls_test();
if (part=="test-plate") {
    translate([0,-16,0]) fit_test();
    translate([0,2,0]) controls_test();
}
if (part=="tray-frame") color(tray_color) test_frame(false);
if (part=="lid-frame") test_frame(true);
if (part=="pipe-xl") pipe_xl();
// Same print transform as the strip, with its bore at X=16, Y=2.
if (part=="pipe-test-xl") translate([16,2,face]) rotate([180,0,0])
    translate([-pipe_xy[0],-pipe_xy[1],0]) pipe_xl();
if (part=="screw") screw();
if (part=="feet" || assembly) translate([0,0,-lift/3]) color("#25211e") feet();
if (part=="pipe" || assembly) translate([0,0,.53*lift]) color("#96c94c") pipe();
if (part=="boot" || assembly) at(boot_xy,.53*lift) color(button_color) plunger(boot_height);
if (part=="reset-4.3") at(reset_xy) color(button_color) plunger(pcb+4.3);
if (part=="reset" || assembly) at(reset_xy,.53*lift) color(button_color) plunger(reset_height);
// Fixed lengths, longest on the left. Print the visible faces on the bed.
if (part=="reset-fit") for(i=[0:2])
    translate([(i-1)*14,0,button_z]) rotate([180,0,0])
        color(button_color) plunger(button_z-(2.8-i*.1)-free_play);
if (assembly && (lift>0 || $preview)) mounts() translate([0,0,seat+1.6*lift]) color("silver") screw();
