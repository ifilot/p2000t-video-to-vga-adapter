# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""
Parametric 3D models (coloured STEP) for the two board-edge connectors of the
P2000T video-to-VGA adapter, made to drop into the project footprints with
offset 0 and rotation 0:

  ICD15S13E4GV00LF.step  DE-15 HD (VGA) female, right angle, #4-40 screwlocks,
                         closed body (Assmann A-HD-F-15-A/KG-T, Reichelt
                         "HD 15FW"; footprint lists Amphenol ICD15S13E4GV00LF)
                         -> vga.pretty/VGA
  SDF-60J.step           DIN 45322 6-pin 240 deg socket, right angle
                         (Lumberg 0105 06 / Reichelt LUM 010599 06)
                         -> din6-socket.pretty/SDF-60J

Model frame = KiCad 3D frame: X = footprint x, Y = -footprint y, Z up from
the PCB top surface. Pin, peg and body positions follow the footprints;
other dimensions follow the D-sub / DIN standards and are approximations of
the real parts (manufacturer drawings were not available).

Requires CadQuery (pip install cadquery). Run:  python make_connector_models.py
"""
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

STEEL = cq.Color(0.78, 0.78, 0.76)
NICKEL = cq.Color(0.70, 0.70, 0.68)
BLACK = cq.Color(0.04, 0.04, 0.045)
TIN = cq.Color(0.85, 0.85, 0.82)
GOLD = cq.Color(0.86, 0.68, 0.28)


def cyl(p0, p1, d):
    """Solid cylinder between two points."""
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane().add(cq.Solid.makeCylinder(d / 2, v.Length, cq.Vector(*p0), v.normalized()))


def ball(p, d):
    return cq.Workplane().add(cq.Solid.makeSphere(d / 2, cq.Vector(*p), angleDegrees1=-90, angleDegrees2=90))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def strip(p0, p1, w, t):
    """Flat metal strip of width w (along X) and thickness t from (y0, z0) to (y1, z1)."""
    (y0, z0), (y1, z1) = p0, p1
    L = math.hypot(y1 - y0, z1 - z0)
    a = math.degrees(math.atan2(z1 - z0, y1 - y0))
    return (cq.Workplane().box(w, L + t, t).rotate((0, 0, 0), (1, 0, 0), a)
            .translate((0, (y0 + y1) / 2, (z0 + z1) / 2)))


def union_all(parts):
    out = None
    for p in parts:
        out = p if out is None else out.union(p)
    return out


# ---------------------------------------------------------------------------
# VGA: Assmann A-HD-F-15-A/KG-T (closed body, nickel board-lock brackets)
# Datasheet: flange 30.8 x 12.5, screwlocks 25.00 apart, shell 16.30 x 7.9,
# shell protrudes 6.0, first pin row 8.75 behind the flange, rows 2.54 apart
# ---------------------------------------------------------------------------
def make_vga():
    fl_w, fl_h, fl_t = 30.81, 12.55, 0.9      # flange
    zc = fl_h / 2                             # D centre height
    jx = 12.495                               # #4-40 screwlocks / board locks
    shell_len = 6.0                           # D shell in front of the flange
    shell_t = 0.45
    d_top, d_h, d_ang = 16.3, 7.9, 10.0       # female DE shell (outside), datasheet D x 7.9
    hex_af, hex_len = 4.8, 4.6
    lip_back = fl_t + 3.8                     # rear of the full-width front lip (2.6 + 1.2 tiers)
    body_back = 16.0                          # rear of the central block
    blk_hw = 8.2                              # central block half width (photos)
    bay_x0, bay_x1 = 9.3, 14.95               # side pockets holding the board locks

    def d_profile(top, h):
        dx = h * math.tan(math.radians(d_ang))
        return [(-top / 2, zc + h / 2), (top / 2, zc + h / 2),
                (top / 2 - dx, zc - h / 2), (-top / 2 + dx, zc - h / 2)]

    # flange (stamped shell plate)
    flange = (cq.Workplane("XZ").center(0, zc).rect(fl_w, fl_h).extrude(-fl_t)
              .edges("|Y").fillet(0.6))
    for s in (-1, 1):
        flange = flange.cut(cyl((s * jx, -1, zc), (s * jx, 2, zc), 3.1))

    # D shell, open at the front, with EMI dimples
    outer = (cq.Workplane("XZ").polyline(d_profile(d_top, d_h)).close().extrude(shell_len)
             .edges("|Y").fillet(1.3))
    inner = (cq.Workplane("XZ").polyline(d_profile(d_top, d_h)).close()
             .offset2D(-shell_t, "intersection").extrude(shell_len + fl_t + 0.1)
             .translate((0, 0.05 + fl_t, 0)).edges("|Y").fillet(0.85))
    shell = outer.cut(inner)
    for sx in (-4.2, 4.2):
        shell = shell.union(ball((sx, -3.6, zc + d_h / 2 - 0.25), 1.1))
        shell = shell.union(ball((sx * 0.75, -3.6, zc - d_h / 2 + 0.25), 1.1))
    shell = shell.cut(inner)
    metal = flange.union(shell)

    # insulator with 15 socket contacts
    face_y = -(shell_len - 0.7)
    ins = (cq.Workplane("XZ").polyline(d_profile(d_top, d_h)).close()
           .offset2D(-shell_t - 0.02, "intersection").extrude(-face_y + fl_t)
           .translate((0, fl_t, 0)).edges("|Y").fillet(0.8))
    ins = ins.faces("<Y").edges().chamfer(0.25)
    row_top = [4.315, 2.025, -0.265, -2.555, -4.845]
    row_mid = [5.455, 3.165, 0.875, -1.415, -3.705]
    holes = ([(x, zc + 1.98) for x in row_top] + [(x, zc) for x in row_mid]
             + [(x, zc - 1.98) for x in row_top])
    contacts = []
    for (x, z) in holes:
        ins = ins.cut(cyl((x, face_y - 1, z), (x, face_y + 2.2, z), 1.0))
        ins = ins.cut(cq.Workplane().add(cq.Solid.makeCone(0.85, 0.5, 0.35, cq.Vector(x, face_y - 0.01, z),
                                                           cq.Vector(0, 1, 0))))
        contacts.append(cyl((x, face_y + 1.4, z), (x, face_y + 2.3, z), 0.9))
    contacts = union_all(contacts)

    # moulded body: two-tier full-width front lip, closed central block and two
    # open-topped side pockets (thin walls, a floor with the board-lock hole)
    lip = box(-fl_w / 2, fl_w / 2, fl_t, lip_back, 0, fl_h).edges("|Y").fillet(0.5)
    lip = lip.cut(box(-fl_w / 2 - 1, fl_w / 2 + 1, fl_t + 2.6, lip_back + 1, fl_h - 0.7, fl_h + 1))
    block = box(-blk_hw, blk_hw, lip_back - 0.1, body_back, 0, 11.2)
    block = block.edges("|Y and >Z").fillet(1.0).edges("|X and >Y and >Z").fillet(1.0)
    parts = [lip, block]
    for s in (-1, 1):
        def bx(x0, x1, *yz):
            return box(min(s * x0, s * x1), max(s * x0, s * x1), *yz)
        parts += [bx(blk_hw - 0.2, bay_x0, lip_back - 0.1, body_back, 0, 5.0),        # inner rib
                  bx(bay_x1, fl_w / 2 - 0.1, lip_back - 0.1, body_back, 0, 5.0),      # outer wall
                  bx(bay_x0 - 0.1, bay_x1 + 0.1, lip_back - 0.1, body_back, 0, 0.8),  # floor
                  bx(bay_x0 - 0.1, bay_x1 + 0.1, body_back - 0.5, body_back, 0, 1.6)]  # back sill
    body = union_all(parts)
    for s in (-1, 1):   # stud bores through the lip, board-lock holes in the floors
        body = body.cut(cyl((s * jx, 0, zc), (s * jx, lip_back + 0.1, zc), 3.0))
        body = body.cut(cyl((s * jx, 11.43, -1), (s * jx, 11.43, 2), 4.4))

    # screwlocks: hex standoffs with a #4-40 bore, threaded studs behind the lip
    studs = []
    for s in (-1, 1):
        x = s * jx
        h = (cq.Workplane("XZ", origin=(x, 0, zc))
             .polygon(6, hex_af / math.cos(math.radians(30))).extrude(hex_len))
        h = h.cut(cyl((x, -hex_len - 0.1, zc), (x, -0.5, zc), 2.5))
        studs.append(h)
        studs.append(cyl((x, 0, zc), (x, lip_back + 3.6, zc), 2.3))
        studs.append(cyl((x, lip_back, zc), (x, lip_back + 0.45, zc), 4.2))
        for k in range(8):
            y = lip_back + 0.75 + 0.36 * k
            studs.append(cyl((x, y, zc), (x, y + 0.2, zc), 2.85))
    hexes = union_all(studs)

    # nickel board-lock brackets: an upright plate clamped on the stud against the
    # lip, bent below the stud into a plate sloping down and back to the PCB,
    # slotted tongue, forked tab through the board-lock hole
    brackets = []
    zb = zc - 1.7                                       # bend line below the stud
    y0, z0, y1, z1 = lip_back + 0.2, zb, 11.43, 1.6
    L = math.hypot(y1 - y0, z1 - z0)
    ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
    for s in (-1, 1):
        x = s * jx
        upright = box(x - 2.4, x + 2.4, lip_back, lip_back + 0.4, zb - 0.2, zc + 1.9)
        upright = upright.edges("|Y and >Z").fillet(0.6)
        plate = (box(-2.4, 2.4, 0, 0.45 * L, -0.2, 0.2)
                 .union(box(-1.7, 1.7, 0.4 * L, L + 0.2, -0.2, 0.2))
                 .cut(box(-0.45, 0.45, 0.5 * L, 0.9 * L, -1, 1)))
        plate = plate.edges("|Z").fillet(0.15)
        plate = plate.rotate((0, 0, 0), (1, 0, 0), ang).translate((x, y0, z0))
        b = upright.union(plate).cut(cyl((x, lip_back - 1, zc), (x, lip_back + 1, zc), 2.4))
        tab = box(x - 1.5, x + 1.5, y1 - 0.2, y1 + 0.2, -0.3, z1 + 0.1)
        legs = union_all([box(x + d0, x + d1, y1 - 0.3, y1 + 0.3, -3.2, 0)
                          for (d0, d1) in ((-1.4, -0.3), (0.3, 1.4))])
        brackets.append(b.union(tab).union(legs))
    brackets = union_all(brackets)

    # contact tails (the pins are hidden inside the closed body)
    py = {zc + 1.98: 13.97, zc: 11.43, zc - 1.98: 8.89}
    pins = union_all([cyl((x, py[z], 0.5), (x, py[z], -3.0), 0.6).union(ball((x, py[z], -3.0), 0.6))
                      for (x, z) in holes])

    a = cq.Assembly(name="ICD15S13E4GV00LF")
    a.add(metal, name="shell", color=STEEL)
    a.add(hexes, name="screwlocks", color=NICKEL)
    a.add(ins, name="insulator", color=BLACK)
    a.add(body, name="body", color=BLACK)
    a.add(contacts, name="contacts", color=GOLD)
    a.add(pins, name="pins", color=TIN)
    a.add(brackets, name="boardlocks", color=NICKEL)
    return a


# ---------------------------------------------------------------------------
# DIN-6: Lumberg 0105 06 (Reichelt LUM 010599 06), DIN 45322 6-pin 240 deg,
# right angle, all-plastic PBT housing. Datasheet: front plate 21.2 x 19.5,
# 1 mm plate + 1.5 mm step (18.2 wide), body 18 wide, 19 deep overall,
# bore 13.9, insert 11.8 on a 9.75 mm axis, 7 mm pin circle, 2.7 mm key.
# Rear (solid wall with the leads in moulded grooves, three-foot base) from
# photos of the fitted part. Pins sit on the SDF-60J footprint pads (pins 2/4 and 6
# are 0.5 / 1.0 mm further back there than in Lumberg's layout).
# ---------------------------------------------------------------------------
def make_din():
    front = 12.5                 # front face (footprint y = -12.5)
    back = front - 19.0
    plate_hw, plate_h, plate_t = 10.6, 19.5, 1.0
    step_hw, step_t = 9.1, 1.5
    body_hw, body_h = 9.0, 18.8
    zc = 9.75                    # socket axis height
    bore, insert_d = 13.9, 11.8
    pin_r = 3.5                  # 7 mm pin circle
    core_back = 0.5              # rear face of the solid core behind the insert
    roof_back = -2.5             # rear face of the rails / roof and side walls (rear photos)
    shoulder_h, band_z = 14.7, 12.2   # rails stand free above 14.7 (rear photos)
    rail_x0, rail_x1 = 1.35, 7.6  # rails either side of the 2.7 mm slot

    plate = box(-plate_hw, plate_hw, front - plate_t, front, 0, plate_h).edges("|Y").fillet(0.3)
    plate = plate.faces(">Y").edges().chamfer(0.2)
    step_y0 = front - plate_t - step_t
    step = box(-step_hw, step_hw, step_y0, front - plate_t + 0.05, 0, plate_h - 0.4)
    core = box(-body_hw, body_hw, roof_back, step_y0 + 0.05, 0, shoulder_h)   # solid rear wall
    rails = [box(s * rail_x0 if s > 0 else -rail_x1, rail_x1 if s > 0 else -rail_x0, roof_back, step_y0 + 0.05,
                 shoulder_h - 0.05, body_h) for s in (-1, 1)]
    housing = box(-rail_x1, rail_x1, roof_back, step_y0 + 0.05, shoulder_h - 0.05, zc + bore / 2 - 0.4)
    # base frame with three feet, reaching back to the full 19 mm depth
    feet = [box(x0, x1, back, roof_back + 0.05, 0, 4.2) for (x0, x1) in ((-8.6, -5.2), (-1.85, 1.85), (5.2, 8.6))]
    bar = box(-8.6, 8.6, -3.6, roof_back + 0.05, 0, 3.0)
    body = union_all([plate, step, core, housing, bar] + rails + feet)
    for s in (-1, 1):
        body = body.cut(box(s * 7.0 - 0.6, s * 7.0 + 0.6, back + 0.5, back + 1.7, -1, 5))       # square holes
        body = body.cut(cyl((s * 7.0, -3.9, 3.8), (s * 7.0, -3.9, 4.4), 1.2))                  # round marks
        body = body.cut(box(s * body_hw - 0.5, s * body_hw + 0.5, 1.5, 8.0, 2.5, band_z))       # side reliefs
        body = body.cut(cyl((s * 4.5, 4.0, body_h - 0.25), (s * 4.5, 4.0, body_h + 1), 1.2))   # rail marks
    body = body.cut(box(-1.1, 1.1, -6.2, -5.4, -1, 5))                                         # pin 6 slot
    for x in (-6.6, -2.6, 2.6, 6.6):                                     # windows in the rails' rear faces
        body = body.cut(box(x - 0.85, x + 0.85, roof_back - 0.1, roof_back + 1.5, 16.3, 17.8))

    # the leads lie in grooves and small pockets moulded into the solid rear wall
    def groove(pts, w, depth):
        parts = []
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, z1 - z0)
            g = (cq.Workplane().box(L, depth + 0.1, w).translate((0, roof_back + (depth - 0.1) / 2, 0))
                 .rotate((0, 0, 0), (0, 1, 0), -math.degrees(math.atan2(z1 - z0, x1 - x0)))
                 .translate(((x0 + x1) / 2, 0, (z0 + z1) / 2)))
            parts.append(g)
        parts += [cyl((x, roof_back - 0.1, z), (x, roof_back + depth, z), w) for (x, z) in pts]
        return union_all(parts)
    for s in (-1, 1):
        body = body.cut(groove([(s * 1.2, 13.2), (s * 7.0, 10.8), (s * 7.5, 10.2), (s * 7.5, 4.2)], 1.1, 0.9))
        body = body.cut(groove([(s * 2.9, 10.7), (s * 2.9, 7.0), (s * 5.0, 4.2)], 1.8, 1.2))
        body = body.cut(cyl((s * 6.0, roof_back - 0.1, 13.6), (s * 6.0, roof_back + 0.3, 13.6), 2.4))  # moulding marks
        for x0, x1 in ((s * 1.35, s * 1.95), (s * 7.0, s * 7.7)):                                  # rail side grooves
            body = body.cut(box(min(x0, x1), max(x0, x1), roof_back - 0.1, step_y0, body_h - 2.3, body_h - 1.0))
    body = body.cut(box(-1.3, 1.3, roof_back - 0.1, roof_back + 1.4, 4.2, 11.8))                 # pin 6 channel
    # bore with a rounded mouth; annular gap for the plug shell around the insert
    body = body.cut(cyl((0, 2.0, zc), (0, front + 1, zc), bore))
    body = body.cut(cq.Workplane().add(cq.Solid.makeCone(bore / 2, bore / 2 + 0.45, 0.45,
                                                         cq.Vector(0, front - 0.45, zc), cq.Vector(0, 1, 0))))
    ins_face = front - 1.6
    insert = cyl((0, 1.9, zc), (0, ins_face, zc), insert_d)
    insert = insert.faces(">Y").edges().chamfer(0.3)
    # key notch at the top (through the insert edge into the bore wall), small notch at the bottom
    key = box(-1.35, 1.35, ins_face - 9.0, front + 1, zc + 4.65, zc + bore / 2 + 0.7)
    insert = insert.cut(key)
    body = body.cut(key)
    insert = insert.cut(box(-1.2, 1.2, ins_face - 2.0, front, zc - insert_d / 2 - 0.1, zc - insert_d / 2 + 0.45))

    # contact openings: slot plus a round bulge, oriented as in the drawing
    def opening(x, z, ang):
        sl = (cq.Workplane("XZ").center(x, z).slot2D(3.3, 0.8, ang).extrude(9.0)
              .translate((0, ins_face + 0.01, 0)))
        return sl.union(cyl((x, ins_face - 9.0, z), (x, ins_face + 0.01, z), 1.25))
    pos = {60: -28, 300: 28, 120: 90, 240: 90, 180: 90}   # slot angles, seen from the front as drawn
    contacts = []
    for a, ang in pos.items():
        x, z = pin_r * math.sin(math.radians(a)), zc + pin_r * math.cos(math.radians(a))
        insert = insert.cut(opening(x, z, ang))
        contacts.append(box(x - 0.15, x + 0.15, ins_face - 7.0, ins_face - 2.2, z - 0.9, z + 0.9)
                        if ang == 90 else
                        box(x - 0.9, x + 0.9, ins_face - 7.0, ins_face - 2.2, z - 0.15, z + 0.15)
                        .rotate((x, 0, z), (x, 1, z), ang))
    insert = insert.cut(opening(0.0, zc, 0))
    contacts.append(box(-0.9, 0.9, ins_face - 7.0, ins_face - 2.2, zc - 0.15, zc + 0.15))
    contacts = union_all(contacts)
    body = body.union(insert)
    # the key notch is see-through: it runs back along the top slot (front and rear photos)
    body = body.cut(box(-1.35, 1.35, roof_back + 1.5, front + 1, 14.4, 17.6))

    # contact tab standing in the top slot, and a strip over the insert housing
    zs = zc + bore / 2 - 0.4
    tab = union_all([                                       # contact strip on the floor of the key passage
        strip((step_y0 - 0.5, 14.55), (3.0, 14.55), 1.6, 0.3),
        strip((3.0, 14.55), (2.2, 15.3), 1.6, 0.3),
    ])

    yw = roof_back + 0.7

    def wire(pts, d=0.6):
        parts = [cyl(p0, p1, d) for p0, p1 in zip(pts, pts[1:])] + [ball(p, d) for p in pts]
        return union_all(parts)

    # contact tails, exposed in the open rear (from the rear photos)
    pins = []
    for s in (-1, 1):
        pins.append(wire([(s * 1.2, yw, 13.2), (s * 7.0, yw, 10.8), (s * 7.5, yw, 10.2), (s * 7.5, yw, 3.0),
                          (s * 7.5, 0.0, 2.0), (s * 7.5, 0.0, -3.3)]))  # 1/5, back into the body to its pad
        pins.append(wire([(s * 2.9, yw, 10.7), (s * 2.9, yw, 7.0), (s * 4.7, yw, 4.6), (s * 5.0, -3.0, 3.6),
                          (s * 5.0, -3.0, -3.3)]))  # 2/4
        pins.append(box(s * 5 - 0.4, s * 5 + 0.4, 10.0 - 0.25, 10.0 + 0.25, -3.3, 1.0))      # front pins
    pins.append(box(-0.4, 0.4, -0.25, 0.25, -3.3, 1.0))                                       # pin 3
    pins.append(union_all([                                                                   # pin 6 band
        strip((roof_back + 0.8, 11.4), (roof_back - 0.3, 9.8), 2.2, 0.35),    # pin 6 band arcs out
        strip((roof_back - 0.3, 9.8), (-3.9, 7.6), 2.2, 0.35),
        strip((-3.9, 7.6), (-5.3, 5.6), 2.2, 0.35),
        strip((-5.3, 5.6), (-5.8, 4.0), 2.2, 0.35),
        strip((-5.8, 4.0), (-5.8, 2.0), 2.0, 0.35),
        strip((-5.8, 2.0), (-5.8, -3.3), 0.8, 0.35),
    ]))
    pins = union_all(pins)

    a = cq.Assembly(name="Lumberg_0105_06")
    a.add(body, name="body", color=BLACK)
    a.add(tab, name="contact_tab", color=TIN)
    a.add(contacts, name="contacts", color=TIN)
    a.add(pins, name="pins", color=TIN)
    return a


if __name__ == "__main__":
    for name, make in (("ICD15S13E4GV00LF", make_vga), ("SDF-60J", make_din)):
        assy = make()
        out = os.path.join(HERE, name + ".step")
        assy.export(out)
        print("wrote", out)
