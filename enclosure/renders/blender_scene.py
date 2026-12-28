# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""
Blender (Cycles) scene for the product renders of the adapter in its enclosure.

    blender -b -P blender_scene.py -- WORKDIR [SAMPLES] [RES_PERCENT] [VIEWS]

WORKDIR must contain:
  board.glb               the KiCad export with the Pico 2 STEP model
  heatsink.stl, screw.stl, feet.stl from make_render_props.py

The print meshes are loaded directly from enclosure/.

VIEWS is a comma-separated list out of front, back, top, vga, vgaback, vgatop,
din, dinback, pcb, parts and exploded (default: front,back,exploded). Each view is written to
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
CASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(D, "out"), exist_ok=True)
PT = 7.7 * MM  # PCB underside above the ground, including the feet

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
    """Fine orange-peel texture of the printed plastic."""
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

def galaxy_black():
    """Scatter fine reflective flecks through the dark PLA in object space."""
    m = stipple(pmat("Prusament PLA Galaxy Black", (0.021, 0.021, 0.026), 0.62), strength=0.28)
    nt = m.node_tree
    shader = nt.nodes["Principled BSDF"]
    flecks = nt.nodes.new("ShaderNodeTexVoronoi")
    flecks.inputs["Scale"].default_value = 1650
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bright, dark = ramp.color_ramp.elements
    bright.position, bright.color = 0.055, (0.55, 0.55, 0.57, 1)
    dark.position, dark.color = 0.155, shader.inputs["Base Color"].default_value
    coords = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coords.outputs["Object"], flecks.inputs["Vector"])
    nt.links.new(flecks.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    return m

M_TRAY = galaxy_black()
M_PLATE = stipple(pmat("lid", (0.82, 0.70, 0.48), 0.62), strength=0.27)
M_BUTTON = pmat("AzureFilm PLA Neon Red", (1.0, 0.008, 0.023), 0.52, spec=0.26)
M_PIPE = pmat("light pipe", (0.075, 0.65, 0.012), 0.33, spec=0.1)
M_FEET = pmat("rubber", (0.022, 0.018, 0.017), 0.85)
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
pcb.location = (-153.67 * MM, 82.55 * MM, PT)
for r in roots:
    r.parent = pcb

def refdes_of(o):
    import re
    while o is not None:
        m = re.match(r"(J[1-5])(?![0-9])", o.name)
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
    if rd in ("J2", "J3", "J4"):  # unpopulated test headers
        o.hide_render = True
        continue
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
def prop(name, mat, folder=D):
    bpy.ops.wm.stl_import(filepath=os.path.join(folder, name + ".stl"), global_scale=MM)
    o = bpy.context.selected_objects[0]
    o.data.materials.append(mat)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return o

# The KiCad SW1 model is 4.3 mm high. The clear XL pipe stays with the lid.
tray = prop("bottom", M_TRAY, CASE)
plate = prop("top", M_PLATE, CASE)
pipe = prop("pipe-xl", M_PIPE, CASE)
buttons = [prop("boot", M_BUTTON, CASE), prop("reset-4.3", M_BUTTON, CASE)]
feet = prop("feet", M_FEET)
for o in [tray, plate, pipe, feet] + buttons:
    o.location.z = PT

bpy.context.view_layer.update()
hx, hy = 0, -0.5 * MM
hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((hx, hy, 0.05)), Vector((0, 0, -1)))
chip_top = loc.z if hit else PT + 3.5 * MM
print("Processor top z (mm):", round(chip_top / MM, 3))
heatsink = prop("heatsink", M_ALU)
HS_Z = chip_top + 0.25 * MM - PT          # thermal tape, height relative to the PCB empty
heatsink.location = (hx, hy, PT + HS_Z)
SEAT = PT + 4.0 * MM
screws = []
for sx in (-1, 1):
    for sy in (-1, 1):
        o = prop("screw", M_SS) if not screws else screws[0].copy()
        if screws:
            sc.collection.objects.link(o)
        o.location = ((0.127 + sx * 37.973) * MM, sy * 30.48 * MM, SEAT)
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
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
if "OPTIX" in {item[0] for item in prefs.get_device_types(bpy.context)}:
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    if any(d.type == "OPTIX" for d in prefs.devices):
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        sc.cycles.device = "GPU"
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
E_PCB, E_HS, E_PLATE, E_SCR = 0.031, 0.012, 0.082, 0.024   # lifts (m)
BOSS_TOP = PT
guides = []
def dashed(x, y, z0, z1, dash=1.8 * MM, gap=1.2 * MM, d=0.32 * MM):
    z = z0
    while z < z1 - 0.2 * MM:
        ze = min(z + dash, z1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=d / 2, depth=ze - z, location=(x, y, (z + ze) / 2))
        o = bpy.context.object; o.data.materials.append(M_GUIDE); guides.append(o)
        z = ze + gap

for o in screws:
    tip = SEAT + E_PLATE + E_SCR - 8.0 * MM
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
    "front": dict(az=-35, el=32, dist=0.37, target=(0, 0, 0.012), fstop=28),
    "back": dict(az=145, el=28, dist=0.37, target=(0, 0, 0.012), fstop=28),
    "vga": dict(az=-70, el=18, dist=0.275, target=(-0.045, 0.00665, 0.0156), fstop=18),
    "din": dict(az=60, el=20, dist=0.28, target=(0.04146, 0.01389, 0.019), fstop=18),
    "exploded": dict(az=-30, el=25, dist=0.56, target=(0.002, 0, 0.056), fstop=22),
    "pcb": dict(az=-32, el=36, dist=0.30, target=(0.002, 0.002, 0.006), fstop=16),
    "dinback": dict(az=-90, el=14, dist=0.15, target=(0.024, 0.0139, 0.018), fstop=16),
    "vgaback": dict(az=90, el=42, dist=0.15, target=(-0.036, 0.0066, 0.0100), fstop=18),
    "vgatop": dict(az=90, el=74, dist=0.15, target=(-0.036, 0.0066, 0.0060), fstop=18),
    "top": None,
}
for v in VIEWS:
    if v == "parts":
        continue
    expl = v == "exploded"
    only_pcb = v in ("pcb", "dinback", "vgaback", "vgatop")
    plate.location.z = pipe.location.z = PT + (E_PLATE if expl else 0)
    for o in buttons:
        o.location.z = plate.location.z
    pcb.location.z = PT + (E_PCB if expl else 0)
    heatsink.location.z = pcb.location.z + HS_Z + (E_HS if expl else 0)
    for o in screws:
        o.location.z = SEAT + (E_PLATE + E_SCR if expl else 0)
    for o in [tray, plate, pipe, feet] + buttons + screws:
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

# Lay out the two printed halves side by side for the assembly instructions.
if "parts" in VIEWS:
    lid_parts = [plate, pipe] + buttons
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o not in [tray, floor] + lid_parts
    tray.location = (51 * MM, 6 * MM, 6.5 * MM)
    for o in lid_parts:
        o.location = (-51 * MM, -6 * MM, -1.6 * MM)
    r.resolution_x, r.resolution_y = 1800, 920
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 215 * MM
    cam.data.dof.use_dof = False
    aim(8, 53, 0.5, target=(0, 0, 0.006))
    r.filepath = os.path.join(D, "out", "render_parts.png")
    bpy.ops.render.render(write_still=True)
