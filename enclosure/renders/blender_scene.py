# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""
Blender (Cycles) scene for the product renders of the adapter in its enclosure.

    blender -b -P blender_scene.py -- WORKDIR [SAMPLES] [RES_PERCENT] [VIEWS]

WORKDIR must contain:
  board.glb               the PCB with its 3D models, exported from KiCad
  bottom.stl, top.stl     the enclosure parts (enclosure/*.stl)
  heatsink.stl, screw.stl render props, made by make_render_props.py

VIEWS is a comma-separated list out of front, back, top, vga, vgaback, vgatop,
din, dinback, pcb and exploded (default: front,back,exploded). Each view is written to
WORKDIR/out/render_<view>.png; the exploded view also writes
anchors_exploded.json for annotate_exploded.py.
"""
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
D = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 256
RES = int(argv[2]) if len(argv) > 2 else 50
VIEWS = argv[3].split(",") if len(argv) > 3 else ["front", "back", "exploded"]
MM = 0.001
PT = 3.6 * MM              # PCB underside height inside the tray

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------------------------------------------------------- materials
def pmat(name, col, rough, metal=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    return m

def stipple(m, scale=1400.0, strength=0.55):
    """Fine orange-peel texture of the beige print, as in the photo."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0; nz.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.00008
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

BEIGE = (0.44, 0.335, 0.195)           # photo: sRGB 180/163/138
M_TRAY = stipple(pmat("tray", BEIGE, 0.72, spec=0.4))
M_PLATE = stipple(pmat("plate", BEIGE, 0.72, spec=0.4))
M_ALU = pmat("aluminium", (0.91, 0.91, 0.92), 0.3, metal=1.0)
M_SS = pmat("stainless", (0.80, 0.80, 0.80), 0.18, metal=1.0)
M_FLOOR = pmat("floor", (0.42, 0.42, 0.43), 0.5)
M_NICKEL = pmat("nickel", (0.80, 0.79, 0.76), 0.22, metal=1.0)
M_STEEL = pmat("steel", (0.75, 0.75, 0.73), 0.32, metal=1.0)
M_GOLD = pmat("gold", (1.0, 0.76, 0.33), 0.2, metal=1.0)
M_TIN = pmat("tin", (0.85, 0.85, 0.83), 0.3, metal=1.0)
M_BLACK = pmat("blackplastic", (0.018, 0.018, 0.02), 0.45, spec=0.45)

# ---------------------------------------------------------------- board
bpy.ops.import_scene.gltf(filepath=os.path.join(D, "board.glb"))
roots = [o for o in bpy.context.selected_objects if o.parent is None]
pcb = bpy.data.objects.new("PCB", None); sc.collection.objects.link(pcb)
pcb.location = (-153.797 * MM, 82.55 * MM, PT)
for r in roots:
    r.parent = pcb

def refdes_of(o):
    import re
    while o is not None:
        m = re.match(r"(J1|J5)(?![0-9])", o.name)
        if m:
            return m.group(1)
        o = o.parent
    return ""

def connector_material(m):
    b = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
    if b is None:
        return None
    c = b.inputs["Base Color"].default_value
    r, g, bl = c[0], c[1], c[2]
    if max(r, g, bl) < 0.1:
        return M_BLACK
    if r > 0.5 and bl < 0.25:
        return M_GOLD
    if r > 0.62:
        return M_TIN
    if max(r, g, bl) > 0.3:
        return M_NICKEL
    return None

for o in bpy.data.objects:
    if o.type != "MESH" or not o.data.materials:
        continue
    rd = refdes_of(o)
    for i, m in enumerate(o.data.materials):
        if m is None:
            continue
        if rd:
            nm = connector_material(m)
            if nm is not None:
                o.data.materials[i] = nm
                continue
        if not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        b.inputs["Alpha"].default_value = 1.0
        b.inputs["Transmission Weight"].default_value = 0.0
        if b.inputs["Metallic"].default_value < 0.5:
            b.inputs["Roughness"].default_value = min(b.inputs["Roughness"].default_value, 0.35)
    for p in o.data.polygons:
        p.use_smooth = True

# ---------------------------------------------------------------- enclosure
def stl(name, mat):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, name + ".stl"), global_scale=MM)
    o = bpy.context.selected_objects[0]
    o.name = name
    o.data.materials.append(mat)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width = 0.15 * MM; bv.segments = 2; bv.limit_method = "ANGLE"
    bv.harden_normals = False
    return o

tray = stl("bottom", M_TRAY)
plate = stl("top", M_PLATE)

# props: heatsink on the RP2040, DIN 912 M3x8 screws on the plate
def prop(name, mat):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, name + ".stl"), global_scale=MM)
    o = bpy.context.selected_objects[0]; o.data.materials.append(mat)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return o

bpy.context.view_layer.update()
hx, hy = -0.125 * MM, -0.5 * MM           # RP2040 window centre
hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((hx, hy, 0.05)), Vector((0, 0, -1)))
chip_top = loc.z if hit else 7.1 * MM
print("RP2040 top z (mm):", round(chip_top / MM, 3))
heatsink = prop("heatsink", M_ALU)
HS_Z = chip_top + 0.25 * MM - PT          # thermal tape, height relative to the PCB empty
heatsink.location = (hx, hy, PT + HS_Z)
TRAY_H = 9.4 * MM
screws = []
for sx in (-1, 1):
    for sy in (-1, 1):
        o = prop("screw", M_SS) if not screws else screws[0].copy()
        if screws:
            sc.collection.objects.link(o)
        o.location = (sx * 37.975 * MM, sy * 30.48 * MM, TRAY_H)
        o.rotation_euler.z = math.radians(17 * (sx + 2 * sy))
        screws.append(o)

# ground plane
bpy.ops.mesh.primitive_plane_add(size=4)
floor = bpy.context.object; floor.data.materials.append(M_FLOOR)

# ---------------------------------------------------------------- lights/world
def area(name, loc, size, power, col):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc
    d = Vector((0, 0, 0.01)) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o

area("Key", (-0.35, -0.30, 0.45), 0.45, 32, (1.0, 0.95, 0.88))
area("Fill", (0.40, -0.25, 0.20), 0.5, 9, (0.85, 0.92, 1.0))
area("Rim", (0.10, 0.45, 0.30), 0.3, 20, (1, 1, 1))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.60, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.25

# ---------------------------------------------------------------- camera
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 85
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 8

def aim(az, el, dist, target=(0, 0, 0.008), fstop=16):
    t = Vector(target)
    a, e = math.radians(az), math.radians(el)
    cam.location = t + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (t - cam.location).length
    cam.data.dof.aperture_fstop = fstop

# ---------------------------------------------------------------- render
r = sc.render
r.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPTIX"
sc.cycles.max_bounces = 12
r.resolution_percentage = RES
r.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -2.6
r.image_settings.file_format = "PNG"

# ---------------------------------------------------------------- exploded-view assembly lines
M_GUIDE = pmat("guide", (0.02, 0.02, 0.025), 0.5)
E_PCB, E_HS, E_PLATE, E_SCR = 0.028, 0.013, 0.074, 0.022   # lifts (m)
BOSS_TOP = 3.6 * MM
guides = []
def dashed(x, y, z0, z1, dash=1.8 * MM, gap=1.2 * MM, d=0.32 * MM):
    z = z0
    while z < z1 - 0.2 * MM:
        ze = min(z + dash, z1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=d / 2, depth=ze - z, location=(x, y, (z + ze) / 2))
        o = bpy.context.object; o.data.materials.append(M_GUIDE); guides.append(o)
        z = ze + gap

for o in screws:
    tip = TRAY_H + E_PLATE + E_SCR - 8.0 * MM
    dashed(o.location.x, o.location.y, BOSS_TOP + 0.3 * MM, tip - 1.5 * MM)
dashed(hx, hy, chip_top + E_PCB + 0.6 * MM, chip_top + E_PCB + E_HS - 0.6 * MM)

# ---------------------------------------------------------------- annotation anchors
def ref_bbox(ref):
    """World bounding box of all meshes under the GLB node of a reference."""
    import re
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        p = o
        while p is not None and not re.match(ref + r"(?![0-9])", p.name):
            p = p.parent
        if p is None:
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi

def dump_anchors(path):
    """Pixel positions of the connector mouths and of a point 20 mm out along
    each mating direction, for the 2D annotation overlay (annotate_exploded.py)."""
    import json
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    out = {"size": [r.resolution_x * r.resolution_percentage // 100,
                    r.resolution_y * r.resolution_percentage // 100]}
    din, vga, pico = ref_bbox("J1"), ref_bbox("J5"), ref_bbox("A1")
    yc = lambda bb: (bb[0].y + bb[1].y) / 2
    xc = lambda bb: (bb[0].x + bb[1].x) / 2
    top = pcb.location.z + 1.6 * MM                     # PCB top surface
    pts = {                                             # mouth centre, mating direction
        "din": (Vector((din[1].x, yc(din), top + 9.75 * MM)), Vector((1, 0, 0))),
        "vga": (Vector((vga[0].x, yc(vga), top + 6.275 * MM)), Vector((-1, 0, 0))),
        "usb": (Vector((xc(pico), pico[1].y, pico[1].z - 1.5 * MM)), Vector((0, 1, 0))),
    }
    for k, (p, d) in pts.items():
        a = world_to_camera_view(sc, cam, p); b = world_to_camera_view(sc, cam, p + 0.02 * d)
        px = lambda q: [q.x * out["size"][0], (1 - q.y) * out["size"][1]]
        out[k] = {"at": px(a), "dir_to": px(b)}
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("ANCHORS", out)

VIEWS_DEF = {
    "front": dict(az=-35, el=32, dist=0.36),
    "back": dict(az=145, el=28, dist=0.36),
    "vga": dict(az=-70, el=18, dist=0.26, target=(-0.03, 0, 0.012), fstop=6),
    "din": dict(az=60, el=20, dist=0.26, target=(0.03, 0.005, 0.014), fstop=6),
    "exploded": dict(az=-30, el=25, dist=0.54, target=(0.002, 0, 0.049), fstop=22),
    "pcb": dict(az=-32, el=36, dist=0.30, target=(0.002, 0.002, 0.006), fstop=16),
    "dinback": dict(az=-90, el=14, dist=0.15, target=(0.0285, 0.0139, 0.0130), fstop=8),
    "vgaback": dict(az=90, el=42, dist=0.15, target=(-0.036, 0.0066, 0.0100), fstop=18),
    "vgatop": dict(az=90, el=74, dist=0.15, target=(-0.036, 0.0066, 0.0060), fstop=18),
    "top": None,
}
for v in VIEWS:
    expl = v == "exploded"
    only_pcb = v in ("pcb", "dinback", "vgaback", "vgatop")
    plate.location.z = E_PLATE if expl else 0
    pcb.location.z = PT + (E_PCB if expl else 0)
    heatsink.location.z = pcb.location.z + HS_Z + (E_HS if expl else 0)
    for o in screws:
        o.location.z = TRAY_H + plate.location.z + (E_SCR if expl else 0)
    for o in [tray, plate] + screws:
        o.hide_render = only_pcb
    for o in guides:
        o.hide_render = not expl
    if v == "top":                         # matches the photo: DIN up, USB left
        r.resolution_x = r.resolution_y = 1800
        cam.data.lens = 180
        cam.location = (0.0, 0.0, 0.62)
        cam.rotation_euler = (0.0, 0.0, -math.pi / 2)
        cam.data.dof.focus_distance = 0.61
        cam.data.dof.aperture_fstop = 22
    else:
        r.resolution_x, r.resolution_y = ((2000, 1500) if v in ("exploded", "pcb") else
                                          (1500, 2000) if v == "dinback" else (2560, 1440))
        cam.data.lens = 85
        aim(**VIEWS_DEF[v])
    if expl:
        dump_anchors(os.path.join(D, "out", "anchors_exploded.json"))
    r.filepath = os.path.join(D, "out", f"render_{v}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", r.filepath)
