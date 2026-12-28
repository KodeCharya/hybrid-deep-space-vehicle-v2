"""Procedural Blender builder for the Hybrid Nuclear-Solar Deep Space Vehicle.

Reads Configuration/spacecraft_parameters.json (1 Blender unit = 1 metre) and
builds the complete modular spacecraft into 15 collections, saves
Blender/hybrid_spacecraft.blend.

Run:
  blender --background --factory-startup --python Blender/build_spacecraft.py
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import materials as materials_mod
import render_settings

CFG_PATH = os.path.join(ROOT, "Configuration", "spacecraft_parameters.json")
with open(CFG_PATH, "r", encoding="utf-8") as f:
    CFG = json.load(f)

MAT = {}
COLL = {}
SEC = {}
D = math.radians

# --------------------------------------------------------------------------
# Low-level helpers
# --------------------------------------------------------------------------

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def setup_collections():
    for name in CFG["collections"]:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COLL[name] = c


def make_section_empties():
    """Section empties hold major assemblies. Used for exploded views."""
    sec_names = [
        "SEC_truss", "SEC_reactor", "SEC_shield", "SEC_powerconv", "SEC_radiator",
        "SEC_solar", "SEC_payload", "SEC_avionics", "SEC_ep", "SEC_ntp",
        "SEC_power", "SEC_thermal", "SEC_antenna", "SEC_labels",
    ]
    for n in sec_names:
        e = new_empty(n, (0, 0, 0), "15_ANIMATION", display="ARROWS")
        SEC[n] = e
    SEC["SEC_truss"]["explode_offset"] = (0.0, 0.0, 0.0)
    SEC["SEC_payload"]["explode_offset"] = (-7.0, 0.0, 0.0)
    SEC["SEC_avionics"]["explode_offset"] = (-3.5, 0.0, 0.0)
    SEC["SEC_ep"]["explode_offset"] = (8.0, 0.0, 0.0)
    SEC["SEC_ntp"]["explode_offset"] = (8.0, 0.0, 0.0)
    SEC["SEC_reactor"]["explode_offset"] = (6.0, 0.0, 0.0)
    SEC["SEC_shield"]["explode_offset"] = (3.0, 0.0, 0.0)
    SEC["SEC_powerconv"]["explode_offset"] = (1.0, 0.0, 0.0)
    SEC["SEC_radiator"]["explode_offset"] = (0.0, 0.0, 0.0)
    SEC["SEC_solar"]["explode_offset"] = (0.0, 0.0, 0.0)
    SEC["SEC_power"]["explode_offset"] = (0.0, 0.0, 0.0)
    SEC["SEC_thermal"]["explode_offset"] = (0.0, 0.0, 0.0)
    SEC["SEC_antenna"]["explode_offset"] = (-3.0, 0.0, 0.0)


def new_empty(name, loc, coll_name, parent=None, display="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = display
    e.empty_display_size = 0.6
    e.location = loc
    COLL[coll_name].objects.link(e)
    if parent is not None:
        e.parent = parent
    return e


def _finish_mesh(name, bm, loc, rot, coll, mat, parent, smooth, bevel):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = Euler(rot)
    if mat:
        me.materials.append(MAT[mat])
    COLL[coll].objects.link(ob)
    if parent is not None:
        ob.parent = parent
    if bevel and bevel > 0:
        m = ob.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
        m.angle_limit = D(40)
    return ob


def box(name, size, loc, coll, mat, rot=(0, 0, 0), parent=None, bevel=0.0,
        smooth=False, explode=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    ob = _finish_mesh(name, bm, loc, rot, coll, mat, parent, smooth, bevel)
    if explode is not None:
        ob["explode_offset"] = explode
    return ob


def _cone_bm(radius1, radius2, depth, segments, cap_ends=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap_ends, cap_tris=False, segments=segments,
                          radius1=radius1, radius2=radius2, depth=depth)
    return bm


def cyl(name, radius, depth, loc, coll, mat, axis="X", radius2=None, segments=24,
        rot=(0, 0, 0), parent=None, smooth=True, bevel=0.0, cap_ends=True,
        explode=None):
    r2 = radius if radius2 is None else radius2
    bm = _cone_bm(radius, r2, depth, segments, cap_ends=cap_ends)
    if axis == "X":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(D(90), 3, "Y"),
                         verts=bm.verts[:])
    elif axis == "Y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(D(-90), 3, "X"),
                         verts=bm.verts[:])
    ob = _finish_mesh(name, bm, loc, rot, coll, mat, parent, smooth, bevel)
    if explode is not None:
        ob["explode_offset"] = explode
    return ob


def sphere(name, radius, loc, coll, mat, parent=None, u=20, v=12,
           scale=(1, 1, 1), smooth=True, explode=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=radius)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = scale
    me.materials.append(MAT[mat])
    COLL[coll].objects.link(ob)
    if parent is not None:
        ob.parent = parent
    if explode is not None:
        ob["explode_offset"] = explode
    return ob


def line(name, p1, p2, radius, coll, mat, parent=None, segments=8, explode=None):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-6:
        return None
    bm = _cone_bm(radius, radius, length, segments)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = (p1 + p2) / 2.0
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    me.materials.append(MAT[mat])
    COLL[coll].objects.link(ob)
    if parent is not None:
        ob.parent = parent
    if explode is not None:
        ob["explode_offset"] = explode
    return ob


def text_obj(name, body, loc, size, coll, mat, rot=(0, 0, 0),
             align_x="CENTER", align_y="CENTER", parent=None, line_spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align_x
    cu.align_y = align_y
    cu.space_line = line_spacing
    cu.extrude = 0.0
    cu.materials.append(MAT[mat])
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = Euler(rot)
    if parent is not None:
        ob.parent = parent
    COLL[coll].objects.link(ob)
    return ob


def camera(name, loc, target, lens, coll, rot=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 3000.0
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = Euler(rot)
    else:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    COLL[coll].objects.link(ob)
    return ob


# --------------------------------------------------------------------------
# Section builders
# --------------------------------------------------------------------------

C = "01_MAIN_STRUCTURE"


def build_truss():
    ov = CFG["overall"]
    x0 = ov["truss_start_x_m"]
    x1 = ov["truss_end_x_m"]
    length = ov["truss_length_m"]
    h = ov["truss_cross_section_m"] / 2.0
    beam = ov["truss_beam_size_m"]
    nbays = 18
    spacing = length / nbays
    col = C
    par = SEC["SEC_truss"]

    # 4 primary longerons
    for sy in (-1, 1):
        for sz in (-1, 1):
            box(f"TR01_longeron_{'p' if sy>0 else 'n'}Y_{'p' if sz>0 else 'n'}Z",
                (length, beam, beam), (0.0, sy * h, sz * h), col, "carbon_fiber",
                parent=par, bevel=0.015)

    # frames (cross members) and nodes
    beam2 = 0.09
    for i in range(nbays + 1):
        xi = x0 + i * spacing
        # cross beams forming rectangle in YZ
        box(f"TR01_frame_{i:02d}_top", (0.10, 2 * h, beam2), (xi, 0, h), col,
            "alu_alloy", parent=par)
        box(f"TR01_frame_{i:02d}_bot", (0.10, 2 * h, beam2), (xi, 0, -h), col,
            "alu_alloy", parent=par)
        box(f"TR01_frame_{i:02d}_pY", (0.10, beam2, 2 * h), (xi, h, 0), col,
            "alu_alloy", parent=par)
        box(f"TR01_frame_{i:02d}_nY", (0.10, beam2, 2 * h), (xi, -h, 0), col,
            "alu_alloy", parent=par)
        for sy in (-1, 1):
            for sz in (-1, 1):
                sphere(f"TR01_node_{i:02d}_{'p' if sy>0 else 'n'}Y_{'p' if sz>0 else 'n'}Z",
                       0.11, (xi, sy * h, sz * h), col, "titanium", parent=par,
                       u=10, v=6)

    # diagonal bracing on 4 faces (alternating zig-zag)
    drad = 0.035
    for i in range(nbays):
        xa = x0 + i * spacing
        xb = x0 + (i + 1) * spacing
        s = 1 if i % 2 == 0 else -1
        # pY and nY faces: diagonal in X-Z plane at y=+-h
        for sy in (-1, 1):
            line(f"TR01_diag_{i:02d}_{'p' if sy>0 else 'n'}Y_a",
                 (xa, sy * h, s * h), (xb, sy * h, -s * h), drad, col,
                 "carbon_fiber", parent=par)
        # pZ and nZ faces: diagonal in X-Y plane at z=+-h
        for sz in (-1, 1):
            line(f"TR01_diag_{i:02d}_{'p' if sz>0 else 'n'}Z_a",
                 (xa, s * h, sz * h), (xb, -s * h, sz * h), drad, col,
                 "carbon_fiber", parent=par)

    # interface rings at both ends
    cyl("TR01_aft_interface_ring", 1.65, 0.16, (x0, 0, 0), col, "alu_alloy",
        axis="X", parent=par, bevel=0.03, segments=32)
    cyl("TR01_fwd_interface_ring", 1.65, 0.16, (x1, 0, 0), col, "alu_alloy",
        axis="X", parent=par, bevel=0.03, segments=32)

    # cable conduits and thermal pipe routing along the truss
    cyl("TR01_cable_conduit_pY", 0.045, length - 1.0, (0, 0.5, h - 0.02), col,
        "cable_black", axis="X", parent=par, segments=10)
    cyl("TR01_cable_conduit_nY", 0.045, length - 1.0, (0, -0.5, h - 0.02), col,
        "cable_black", axis="X", parent=par, segments=10)
    cyl("TR01_thermal_pipe_top", 0.055, length - 1.0, (0, 0, h - 0.03), col,
        "titanium", axis="X", parent=par, segments=12)
    cyl("TR01_thermal_pipe_bot", 0.05, length - 1.0, (0, 0.85, -h + 0.05), col,
        "titanium", axis="X", parent=par, segments=12)

    # payload mounting rails (lateral interface points)
    for i, xi in enumerate((-18.0, -15.0, -12.0, -9.0, -6.0, -3.0, 3.0, 6.0, 9.0, 12.0)):
        box(f"TR01_mount_rail_{i:02d}", (0.14, 0.30, 0.14), (xi, h + 0.15, -h),
            col, "alu_alloy", parent=par)


def build_reactor():
    r = CFG["reactor"]
    sh = CFG["shielding"]
    pc = CFG["power_conversion"]
    pcs = CFG["power_conditioning"]
    cx = r["center_x_m"]
    L = r["length_m"]
    rad = r["radius_m"]
    cr = r["casing_radius_m"]
    col = "02_REACTOR_ASSEMBLY"
    par = SEC["SEC_reactor"]

    # --- Reactor vessel ---
    casing = cyl("R01_reactor_casing", cr, L - 1.0, (cx, 0, 0), col,
                 "reactor_ceramic", axis="X", parent=par, bevel=0.08, segments=40)
    casing["cutaway_hide"] = True
    # rounded end caps
    cyl("R01_aft_cap", cr, 0.55, (cx - (L - 1.0) / 2 - 0.32, 0, 0), col,
        "reactor_ceramic", axis="X", radius2=0.95, parent=par, segments=40,
        bevel=0.03)
    cyl("R01_fwd_cap", 0.95, 0.55, (cx + (L - 1.0) / 2 + 0.32, 0, 0), col,
        "reactor_ceramic", axis="X", radius2=cr, parent=par, segments=40,
        bevel=0.03)
    # inner core representation (visible in cutaway render)
    core = cyl("R01_core_representation", rad * 0.52, L - 1.5, (cx, 0, 0), col,
               "titanium", axis="X", parent=par, segments=28)
    core["cutaway_show"] = True
    cyl("R01_core_heat_exchanger", rad * 0.72, L - 2.4, (cx, 0, 0), col,
        "alu_alloy", axis="X", parent=par, segments=28, cap_ends=False)
    # centre rings / bolted flanges
    for i, dx in enumerate((-1.6, 0.0, 1.6)):
        ring = cyl(f"R01_flange_{i}", r["center_ring_radius_m"], 0.18,
                   (cx + dx, 0, 0), col, "titanium", axis="X", parent=par,
                   bevel=0.03, segments=40)
        ring["cutaway_hide"] = True
        for k in range(12):
            a = k * (2 * math.pi / 12)
            box(f"R01_flange_{i}_bolt_{k:02d}", (0.24, 0.10, 0.10),
                (cx + dx, r["center_ring_radius_m"] * math.cos(a),
                 r["center_ring_radius_m"] * math.sin(a)),
                col, "titanium", rot=(a, 0, 0), parent=par)
    # longitudinal ribs around casing
    for k in range(10):
        a = k * (2 * math.pi / 10) + 0.15
        rib = box(f"R01_rib_{k:02d}", (L - 1.4, 0.13, 0.16),
                  (cx, (cr + 0.05) * math.cos(a), (cr + 0.05) * math.sin(a)),
                  col, "titanium", rot=(a, 0, 0), parent=par)
        rib["cutaway_hide"] = True
    # service panels
    for k, a in enumerate((D(20), D(160), D(250))):
        box(f"R01_service_panel_{k}", (1.5, 0.10, 1.1),
            (cx + 0.3, (cr + 0.06) * math.cos(a), (cr + 0.06) * math.sin(a)),
            col, "alu_alloy", rot=(a, 0, 0), parent=par, bevel=0.02)
    # high-voltage junction box near the rear
    box("R01_hv_junction_box", (0.6, 0.8, 0.6), (cx - 2.0, 0.0, cr + 0.25),
        col, "alu_alloy", parent=par, bevel=0.03)

    # support struts (reactor to forward truss ring)
    n = r["support_strut_count"]
    for k in range(n):
        a = k * (2 * math.pi / n) + D(30)
        p1 = (22.15, 1.45 * math.cos(a), 1.45 * math.sin(a))
        p2 = (23.9, (cr + 0.1) * math.cos(a), (cr + 0.1) * math.sin(a))
        line(f"R01_support_strut_{k}", p1, p2, 0.065, col, "titanium", parent=par)

    # --- Shielding assembly ---
    spar = SEC["SEC_shield"]
    scx = sh["center_x_m"]
    srad = sh["radius_m"]
    sth = sh["thickness_m"]
    shield = cyl("SH01_shield_disc", srad, sth, (scx, 0, 0), col, "shielding",
                 axis="X", parent=spar, bevel=0.05, segments=48)
    shield["cutaway_hide"] = False
    cyl("SH01_shield_rim", srad + 0.10, 0.14, (scx - 0.28, 0, 0), col,
        "titanium", axis="X", parent=spar, segments=48, cap_ends=False)
    cyl("SH01_shield_aft_backing", srad * 0.72, 0.35, (scx - 0.45, 0, 0), col,
        "shielding", axis="X", parent=spar, radius2=srad * 0.9, segments=40)
    # shield-to-truss struts
    for k in range(8):
        a = k * (2 * math.pi / 8) + D(22.5)
        line(f"SH01_strut_{k}", (22.05, 1.5 * math.cos(a), 1.5 * math.sin(a)),
             (scx - 0.30, srad * 0.85 * math.cos(a), srad * 0.85 * math.sin(a)),
             0.055, "11_STRUCTURAL_CONNECTIONS", "titanium", parent=spar)

    # --- Power conversion system (4 units around ring) ---
    ppar = SEC["SEC_powerconv"]
    for k in range(pc["unit_count"]):
        a = k * (2 * math.pi / pc["unit_count"]) + D(45)
        rho = pc["ring_radius_m"]
        sx, sy, sz = pc["unit_size_m"]
        cyl(f"PC01_converter_{k}_body", 0.32, sx, (pc["center_x_m"], rho * math.cos(a), rho * math.sin(a)),
            col, "titanium", axis="X", parent=ppar, bevel=0.02)
        box(f"PC01_converter_{k}_housing", (sx, sy, sz),
            (pc["center_x_m"], rho * math.cos(a), rho * math.sin(a)),
            col, "titanium", rot=(a, 0, 0), parent=ppar, bevel=0.04)
        # heat rejection pipe from converter toward radiator root
        line(f"PC01_converter_{k}_thermal_pipe",
             (pc["center_x_m"], rho * math.cos(a), rho * math.sin(a)),
             (21.0, 1.25 * math.cos(a), 1.25 * math.sin(a)),
             0.045, "10_THERMAL_SYSTEM", "titanium", parent=SEC["SEC_thermal"])
        # electrical conduit from converter to power conditioning
        line(f"PC01_converter_{k}_power_cable",
             (pc["center_x_m"] - sx / 2, rho * math.cos(a), rho * math.sin(a)),
             (pcs["center_x_m"] + 0.5, 1.5 * math.cos(a), 1.5 * math.sin(a)),
             0.035, col, "cable_black", parent=ppar)

    # --- Power conditioning electronics (4 boxes) ---
    for k in range(pcs["box_count"]):
        a = k * (2 * math.pi / pcs["box_count"])
        rho = pcs["ring_radius_m"]
        sx, sy, sz = pcs["box_size_m"]
        box(f"PCS01_conditioning_{k}", (sx, sy, sz),
            (pcs["center_x_m"], rho * math.cos(a), rho * math.sin(a)),
            "09_POWER_SYSTEM", "alu_alloy", rot=(a, 0, 0),
            parent=SEC["SEC_power"], bevel=0.03)


def build_radiator():
    rd = CFG["radiator"]
    col = "03_RADIATOR_SYSTEM"
    par = SEC["SEC_radiator"]
    L = rd["wing_length_x_m"]
    span = rd["wing_span_y_m"]
    thick = rd["wing_thickness_m"]
    sx = rd["panel_segments_x"]
    sy = rd["panel_segments_y"]
    cx = rd["center_x_m"]
    att = rd["attachment_offset_y_m"]

    for side in (1, -1):
        tag = "L" if side > 0 else "R"
        wing = new_empty(f"RD01_wing_empty_{tag}", (cx, side * att, 0.0),
                         "15_ANIMATION", parent=par)
        wing.rotation_euler = Euler((0, 0, 0 if side > 0 else math.pi))
        wing["explode_local_y"] = 4.0
        wing["deploy_axis"] = "Y"
        # under-frame
        box(f"RD01_{tag}_underframe", (L, span, 0.06), (0, span / 2, -0.07),
            col, "carbon_fiber", parent=wing)
        # modular panel segments
        pw = L / sx
        ph = span / sy
        for i in range(sx):
            for j in range(sy):
                px = -L / 2 + (i + 0.5) * pw
                py = (j + 0.5) * ph
                box(f"RD01_{tag}_panel_x{i}_y{j}",
                    (pw - 0.08, ph - 0.08, thick), (px, py, 0.0),
                    col, "radiator_coat", parent=wing, bevel=0.015)
        # perimeter rails along X (root and tip)
        cyl(f"RD01_{tag}_root_hinge_bar", 0.12, L * 0.98, (0, 0.10, 0.12),
            col, "titanium", axis="X", parent=wing, segments=16)
        cyl(f"RD01_{tag}_tip_rail", 0.065, L, (0, span + 0.06, 0.0),
            col, "alu_alloy", axis="X", parent=wing, segments=12)
        # support booms along the span
        for k, bx in enumerate((-L * 0.345, L * 0.345)):
            cyl(f"RD01_{tag}_support_boom_{k}", rd["boom_radius_m"], span + 0.3,
                (bx, span / 2 + 0.1, 0.0), col, "titanium", axis="Y",
                parent=wing, segments=12)
        # hinges at segment boundaries
        for i in range(sx + 1):
            hx = -L / 2 + i * pw
            cyl(f"RD01_{tag}_hinge_{i}", 0.10, 0.26, (hx, 0.22, 0.10),
                col, "titanium", axis="X", parent=wing, segments=14)
        # deployment mechanism at root
        box(f"RD01_{tag}_deploy_mechanism", (0.7, 0.45, 0.35),
            (0, 0.35, 0.22), col, "alu_alloy", parent=wing, bevel=0.03)
        # heat pipes across panels
        n_hp = rd["heat_pipe_count_per_wing"]
        for k in range(n_hp):
            py = span * (k + 0.5) / n_hp
            cyl(f"RD01_{tag}_heat_pipe_{k:02d}", rd["heat_pipe_radius_m"],
                L * 0.97, (0, py, thick / 2 + 0.045), "10_THERMAL_SYSTEM",
                "titanium", axis="X", parent=wing, segments=8)

    # radiator-to-truss mounting rails
    for side in (1, -1):
        for xi in (9.0, 12.0, 15.0, 18.0, 21.0):
            box(f"RD01_mount_bracket_{'L' if side>0 else 'R'}_{int(xi)}",
                (0.28, 0.35, 0.30),
                (xi, side * (CFG["overall"]["truss_cross_section_m"] / 2 + 0.16), 0.0),
                "11_STRUCTURAL_CONNECTIONS", "titanium", parent=par, bevel=0.02)
    cyl("RD01_fluid_loop_pY", 0.06, 13.0, (15.0, 1.32, 0.22),
        "10_THERMAL_SYSTEM", "titanium", axis="X", parent=par, segments=10)
    cyl("RD01_fluid_loop_nY", 0.06, 13.0, (15.0, -1.32, 0.22),
        "10_THERMAL_SYSTEM", "titanium", axis="X", parent=par, segments=10)


def build_solar():
    sa = CFG["solar"]
    col = "04_SOLAR_ARRAYS"
    par = SEC["SEC_solar"]
    L = sa["wing_length_x_m"]
    span = sa["wing_span_y_m"]
    thick = sa["wing_thickness_m"]
    sx = sa["panel_segments_x"]
    sy = sa["panel_segments_y"]
    att = sa["attachment_offset_y_m"]

    for side in (1, -1):
        tag = "L" if side > 0 else "R"
        for wi, cx in enumerate(sa["wing_centers_x_m"]):
            wtag = f"{tag}{wi}"
            wing = new_empty(f"SA01_wing_empty_{wtag}", (cx, side * att, 0.0),
                             "15_ANIMATION", parent=par)
            wing.rotation_euler = Euler((0, 0, 0 if side > 0 else math.pi))
            wing["explode_local_y"] = 3.5
            wing["deploy_axis"] = "Y"
            # frame base plane
            box(f"SA01_{wtag}_frame", (L, span, 0.03), (0, span / 2, -0.045),
                col, "solar_frame", parent=wing)
            pw = L / sx
            ph = span / sy
            for i in range(sx):
                for j in range(sy):
                    px = -L / 2 + (i + 0.5) * pw
                    py = (j + 0.5) * ph
                    box(f"SA01_{wtag}_cell_x{i}_y{j}",
                        (pw - 0.06, ph - 0.06, thick), (px, py, 0.0),
                        col, "solar_cell", parent=wing)
            # central boom along span
            cyl(f"SA01_{wtag}_boom", sa["boom_radius_m"], span + 0.25,
                (0, span / 2 + 0.12, -0.10), col, "solar_frame", axis="Y",
                parent=wing, segments=12)
            # root hinge and rotation joint
            cyl(f"SA01_{wtag}_hinge", sa["hinge_radius_m"], 0.55, (0, 0.12, -0.05),
                col, "titanium", axis="X", parent=wing, segments=16)
            sphere(f"SA01_{wtag}_rotation_joint", 0.17, (0, 0.06, 0.0),
                   col, "titanium", parent=wing, u=14, v=8)
            # harness
            cyl(f"SA01_{wtag}_harness", 0.025, span * 0.95,
                (0.16, span / 2, -0.09), col, "cable_black", axis="Y",
                parent=wing, segments=8)
            # mounting bracket on truss
            box(f"SA01_{wtag}_mount_bracket", (0.4, 0.3, 0.3),
                (cx, side * (CFG["overall"]["truss_cross_section_m"] / 2 + 0.15), 0.0),
                "11_STRUCTURAL_CONNECTIONS", "titanium", parent=par, bevel=0.02)


def build_payload():
    pb = CFG["payload"]
    av = CFG["avionics"]
    col = "05_PAYLOAD_MODULE"
    par = SEC["SEC_payload"]
    cx = pb["center_x_m"]
    L = pb["length_m"]
    rad = pb["radius_m"]

    # main bus shell
    bus = cyl("PB01_bus_shell", rad, L, (cx, 0, 0), col, "payload_white",
              axis="X", parent=par, bevel=0.06, segments=40)
    bus["cutaway_hide"] = True
    # rounded end caps
    cyl("PB01_aft_cap", rad, 0.55, (cx - L / 2 - 0.1, 0, 0), col,
        "payload_white", axis="X", radius2=1.05, parent=par, segments=40)
    cyl("PB01_fwd_cap", 1.05, 0.55, (cx + L / 2 - 0.1, 0, 0), col,
        "payload_white", axis="X", radius2=rad, parent=par, segments=40)
    # MLI bands
    for k, x in enumerate((-27.4, -25.2, -23.0)):
        cyl(f"PB01_mli_band_{k}", rad + 0.03, 0.45, (x, 0, 0), col,
            "gold_mli", axis="X", parent=par, segments=40)
    for k, x in enumerate((-26.3, -24.1)):
        cyl(f"PB01_mli_silver_{k}", rad + 0.025, 0.22, (x, 0, 0), col,
            "silver_mli", axis="X", parent=par, segments=40)
    # service access panels
    for k, a in enumerate((0, D(90), D(180), D(270))):
        box(f"PB01_service_panel_{k}", (1.4, 0.10, 1.0),
            (cx, (rad + 0.05) * math.cos(a), (rad + 0.05) * math.sin(a)),
            col, "alu_alloy", rot=(a, 0, 0), parent=par, bevel=0.02)
    # instrument platforms top and bottom
    box("PB01_instrument_platform_top", (1.7, 1.1, 0.28), (-26.4, 0, rad + 0.18),
        col, "alu_alloy", parent=par, bevel=0.03)
    box("PB01_instrument_platform_bottom", (1.7, 1.1, 0.28), (-26.4, 0, -(rad + 0.18)),
        col, "alu_alloy", parent=par, bevel=0.03)
    # thermal control equipment / louvers
    box("PB01_thermal_control_0", (1.0, 0.7, 0.22), (-24.1, 0, rad + 0.16),
        col, "instrument_gray", parent=par, bevel=0.02)
    box("PB01_thermal_control_1", (1.0, 0.7, 0.22), (-24.1, 0, -(rad + 0.16)),
        col, "instrument_gray", parent=par, bevel=0.02)

    # ---- Avionics modules (external compartments near payload/truss joint) ----
    acol = "06_AVIONICS"
    apar = SEC["SEC_avionics"]
    sx, sy, sz = av["box_size_m"]
    for k in range(av["module_count"]):
        a = k * (2 * math.pi / av["module_count"]) + D(45)
        rho = 1.78
        box(f"AV01_avionics_module_{k}", (sx, 0.6, sz),
            (av["center_x_m"], rho * math.cos(a), rho * math.sin(a)),
            acol, "alu_alloy", rot=(a, 0, 0), parent=apar, bevel=0.03)
        box(f"AV01_connector_{k}", (0.25, 0.12, 0.25),
            (av["center_x_m"] + sx / 2 + 0.1, rho * math.cos(a), rho * math.sin(a)),
            acol, "instrument_gray", rot=(a, 0, 0), parent=apar)
    # avionics data bus box on top of payload-truss interface
    box("AV01_data_bus", (0.5, 0.6, 0.3), (-21.8, 0, 1.35), acol,
        "instrument_gray", parent=apar, bevel=0.02)


def build_antenna_sensors():
    an = CFG["antenna"]
    col = "12_ANTENNAS_AND_SENSORS"
    par = SEC["SEC_antenna"]
    dish = an["hg_dish"]
    dx = dish["center_x_m"]
    dr = dish["radius_m"]
    dd = dish["depth_m"]

    # open thin dish surface (frustum) opening toward -X
    cyl("AN01_hg_dish", dr, dd, (dx, 0, 0), col, "antenna_metal", axis="X",
        radius2=0.22, parent=par, cap_ends=False, segments=56)
    # backing / hub
    cyl("AN01_dish_hub", 0.32, 0.30, (dx + dd / 2 - 0.05, 0, 0), col,
        "alu_alloy", axis="X", parent=par, bevel=0.02)
    # feed horn and struts
    fx = dx - dd / 2 - 0.75
    cyl("AN01_feed_horn", 0.22, 0.40, (fx, 0, 0), col, "antenna_metal", axis="X",
        radius2=0.07, parent=par, segments=20)
    for k in range(3):
        a = k * (2 * math.pi / 3) + D(30)
        rim = (dx - dd / 2 + 0.05, (dr - 0.15) * math.cos(a), (dr - 0.15) * math.sin(a))
        line(f"AN01_feed_strut_{k}", rim, (fx, 0, 0), 0.03, col, "titanium", parent=par)
    # low-gain antennas
    for k in range(an["low_gain_count"]):
        a = k * (2 * math.pi / an["low_gain_count"]) + D(20)
        r0 = 1.65
        base = (-22.9, r0 * math.cos(a), r0 * math.sin(a))
        tip = (-22.9, (r0 + an["low_gain_length_m"]) * math.cos(a),
               (r0 + an["low_gain_length_m"]) * math.sin(a))
        line(f"AN02_low_gain_{k}", base, tip, 0.028, col, "antenna_metal", parent=par)
        sphere(f"AN02_low_gain_base_{k}", 0.09, base, col, "alu_alloy", parent=par,
               u=10, v=6)
    # star trackers (2)
    for k, a in enumerate((D(35), D(-35))):
        r0 = 1.72
        loc = (-23.0, r0 * math.cos(a), r0 * math.sin(a))
        box(f"SENS01_star_tracker_{k}_housing", (0.30, 0.34, 0.34), loc, col,
            "instrument_gray", rot=(a, 0, 0), parent=par, bevel=0.02)
        sphere(f"SENS01_star_tracker_{k}_baffle", 0.15,
               (-23.0, (r0 + 0.22) * math.cos(a), (r0 + 0.22) * math.sin(a)),
               col, "dark_glass", parent=par, u=14, v=8, scale=(0.6, 1.0, 1.0))
    # optical cameras (2) on payload top platform, pointing -X
    for k, y in enumerate((-0.55, 0.55)):
        cyl(f"SENS02_camera_{k}_housing", 0.16, 0.46, (-27.0, y, 1.88), col,
            "instrument_gray", axis="X", parent=par, bevel=0.01)
        cyl(f"SENS02_camera_{k}_lens", 0.135, 0.04, (-27.25, y, 1.88), col,
            "dark_glass", axis="X", parent=par, segments=20)
        box(f"SENS02_camera_{k}_mount", (0.35, 0.30, 0.15), (-27.0, y, 1.68),
            col, "alu_alloy", parent=par, bevel=0.02)
    # LIDAR sensor on instrument platform
    lx = -25.4
    lz = 1.62 + 0.28 + 0.15
    box("SENS04_lidar_base", (0.5, 0.5, 0.12), (lx, 0.25, lz), col, "alu_alloy",
        parent=par, bevel=0.02)
    cyl("SENS04_lidar_body", 0.22, 0.34, (lx, 0.25, lz + 0.22), col,
        "instrument_gray", axis="Z", parent=par, bevel=0.02)
    cyl("SENS04_lidar_aperture", 0.19, 0.03, (lx, 0.25, lz + 0.405), col,
        "dark_glass", axis="Z", parent=par, segments=24)


def build_propulsion_electric():
    ep = CFG["propulsion_electric"]
    col = "07_ELECTRIC_PROPULSION"
    par = SEC["SEC_ep"]
    fx = ep["thrust_frame_x_m"]
    rr = ep["ring_radius_m"]

    # thrust frame ring (8 tangential segments)
    nseg = 8
    chord = 2 * math.pi * rr / nseg * 0.97
    for k in range(nseg):
        a = k * (2 * math.pi / nseg) + D(22.5)
        box(f"EP01_frame_segment_{k}", (0.18, 0.14, chord),
            (fx, rr * math.cos(a), rr * math.sin(a)), col, "titanium",
            rot=(a, 0, 0), parent=par, bevel=0.02)
    # support struts from reactor to ring
    for k in range(6):
        a = k * (2 * math.pi / 6) + D(30)
        line(f"EP01_frame_strut_{k}",
             (26.9, 1.45 * math.cos(a), 1.45 * math.sin(a)),
             (fx, (rr - 0.1) * math.cos(a), (rr - 0.1) * math.sin(a)),
             0.06, "11_STRUCTURAL_CONNECTIONS", "titanium", parent=par)

    # ion thrusters (6)
    for k in range(ep["ion_thruster_count"]):
        a = k * (2 * math.pi / ep["ion_thruster_count"])
        y = rr * math.cos(a)
        z = rr * math.sin(a)
        # gimbal
        sphere(f"EP01_ion_{k}_gimbal", ep["gimbal_radius_m"], (fx + 0.12, y, z),
               col, "titanium", parent=par, u=14, v=8)
        # body
        cyl(f"EP01_ion_{k}_body", ep["ion_thruster_radius_m"],
            ep["ion_thruster_length_m"], (fx + 0.3 + ep["ion_thruster_length_m"] / 2, y, z),
            col, "thruster_metal", axis="X", parent=par, bevel=0.02)
        # discharge chamber / grid rings
        cyl(f"EP01_ion_{k}_ceramic", 0.37, 0.14,
            (fx + 0.3 + ep["ion_thruster_length_m"] + 0.05, y, z), col,
            "thruster_ceramic", axis="X", parent=par)
        cyl(f"EP01_ion_{k}_grid_0", 0.40, 0.045,
            (fx + 0.3 + ep["ion_thruster_length_m"] + 0.13, y, z), col,
            "alu_alloy", axis="X", parent=par)
        cyl(f"EP01_ion_{k}_grid_1", 0.40, 0.045,
            (fx + 0.3 + ep["ion_thruster_length_m"] + 0.20, y, z), col,
            "alu_alloy", axis="X", parent=par)
        # exhaust direction indicator (thin line, subtle)
        x0 = fx + 0.3 + ep["ion_thruster_length_m"] + 0.25
        line(f"EP01_ion_{k}_exhaust_direction", (x0, y, z), (x0 + 0.7, y, z),
             0.016, col, "annotation_line", parent=par)

    # Hall thrusters (4) - modular alternative arrangement, outer ring
    hr = rr + 0.42
    for k in range(ep["hall_thruster_count"]):
        a = k * (2 * math.pi / ep["hall_thruster_count"]) + D(45)
        y = hr * math.cos(a)
        z = hr * math.sin(a)
        sphere(f"EP01_hall_{k}_gimbal", 0.15, (fx + 0.10, y, z), col, "titanium",
               parent=par, u=12, v=8)
        cyl(f"EP01_hall_{k}_body", ep["hall_thruster_radius_m"],
            ep["hall_thruster_length_m"], (fx + 0.28 + ep["hall_thruster_length_m"] / 2, y, z),
            col, "thruster_metal", axis="X", parent=par, bevel=0.015)
        cyl(f"EP01_hall_{k}_ceramic", 0.29, 0.10,
            (fx + 0.28 + ep["hall_thruster_length_m"] + 0.04, y, z), col,
            "thruster_ceramic", axis="X", parent=par)
        # bracket from main ring to hall thruster
        line(f"EP01_hall_{k}_bracket",
             (fx, (rr + 0.05) * math.cos(a), (rr + 0.05) * math.sin(a)),
             (fx + 0.10, y, z), 0.05, col, "alu_alloy", parent=par)

    # PPU housings (4)
    for k in range(ep["ppu_count"]):
        a = k * (2 * math.pi / ep["ppu_count"]) + D(45)
        rho = 2.0
        sx, sy, sz = ep["ppu_box_size_m"]
        box(f"EP01_ppu_{k}", (sx, sy, sz), (27.6, rho * math.cos(a), rho * math.sin(a)),
            col, "alu_alloy", rot=(a, 0, 0), parent=par, bevel=0.03)

    # propellant tanks (4) near rear of truss
    tcol = "09_POWER_SYSTEM"
    tpar = SEC["SEC_power"]
    tr = ep["propellant_tank_radius_m"]
    idx = 0
    for x in ep["propellant_tank_centers_x_m"]:
        for y in (0.78, -0.78):
            sphere(f"PT01_tank_{idx}", tr, (x, y, 0.0), tcol, "titanium",
                   parent=tpar, u=24, v=14)
            cyl(f"PT01_tank_{idx}_band", tr + 0.03, 0.14, (x, y, 0.0), tcol,
                "gold_mli", axis="X", parent=tpar, segments=28, cap_ends=False)
            idx += 1
    # feed lines from tank region to thrust frame
    for k, y in enumerate((0.78, -0.78)):
        line(f"EP01_feed_line_{k}", (20.9, y, 0.0), (28.5, y * 1.15, 0.0),
             0.04, col, "titanium", parent=par)
    # tank support frame
    for k, x in enumerate(ep["propellant_tank_centers_x_m"]):
        box(f"PT01_support_frame_{k}", (0.18, 1.8, 0.14), (x, 0, 0.78), tcol,
            "alu_alloy", parent=tpar)


def build_propulsion_ntp():
    ntp = CFG["propulsion_ntp"]
    col = "08_NUCLEAR_THERMAL_PROPULSION"
    par = SEC["SEC_ntp"]
    # H2 tank
    tx = ntp["tank_center_x_m"]
    tr = ntp["tank_radius_m"]
    sphere("NTP01_h2_tank", tr, (tx, 0, 0), col, "titanium", parent=par, u=24, v=14)
    cyl("NTP01_h2_tank_band", tr + 0.03, 0.20, (tx, 0, 0), col, "gold_mli",
        axis="X", parent=par, segments=28, cap_ends=False)
    # mounting ring / thrust structure
    for k in range(8):
        a = k * (2 * math.pi / 8) + D(22.5)
        box(f"NTP01_mount_frame_{k}", (0.22, 0.14, 1.2),
            (30.1, 1.4 * math.cos(a), 1.4 * math.sin(a)), col, "titanium",
            rot=(a, 0, 0), parent=par, bevel=0.02)
    for k in range(4):
        a = k * (2 * math.pi / 4) + D(45)
        line(f"NTP01_tank_strut_{k}", (30.1, 1.35 * math.cos(a), 1.35 * math.sin(a)),
             (tx + 0.6, 0.9 * math.cos(a), 0.9 * math.sin(a)), 0.06, col,
             "titanium", parent=par)
    # feed lines
    for k, y in enumerate((0.45, -0.45)):
        line(f"NTP01_feed_line_{k}", (tx + 0.9, y, 0), (33.0, y, 0), 0.06, col,
             "titanium", parent=par)
    # engine assembly (external representation only)
    ex = ntp["engine_center_x_m"]
    er = ntp["engine_radius_m"]
    el = ntp["engine_length_m"]
    cyl("NTP01_engine_housing", er, el, (ex, 0, 0), col, "thruster_metal",
        axis="X", parent=par, bevel=0.05, segments=36)
    for k, dx in enumerate((-0.9, 0.0, 0.9)):
        cyl(f"NTP01_engine_flange_{k}", er + 0.08, 0.16, (ex + dx, 0, 0), col,
            "titanium", axis="X", parent=par, bevel=0.02, segments=36)
    box("NTP01_turbopump", (0.7, 0.5, 0.5), (ex - 0.2, er + 0.35, 0), col,
        "alu_alloy", parent=par, bevel=0.03)
    # nozzle (open cone expanding toward +X exit)
    nx = ntp["nozzle_x_m"]
    nl = ntp["nozzle_length_m"]
    ncx = nx - nl / 2
    cyl("NTP01_nozzle", 0.40, nl, (ncx, 0, 0), col, "thruster_metal", axis="X",
        radius2=ntp["nozzle_exit_radius_m"], parent=par, cap_ends=False,
        segments=48)
    cyl("NTP01_nozzle_exit_rim", ntp["nozzle_exit_radius_m"], 0.07,
        (nx - 0.035, 0, 0), col, "shielding", axis="X", parent=par,
        cap_ends=False, segments=48)
    # optional-separate marker struts
    for k in range(3):
        a = k * (2 * math.pi / 3) + D(30)
        line(f"NTP01_support_strut_{k}", (30.6, 1.2 * math.cos(a), 1.2 * math.sin(a)),
             (ex - 1.0, er * 0.9 * math.cos(a), er * 0.9 * math.sin(a)), 0.05,
             col, "titanium", parent=par)

    # hidden by default (separate optional architecture)
    COLL[col].hide_render = True
    COLL[col].hide_viewport = False


def build_power_system():
    ps = CFG["power_system"]
    bat = ps["battery"]
    pmad = ps["pmad"]
    col = "09_POWER_SYSTEM"
    par = SEC["SEC_power"]

    # Battery modules (below truss)
    for k, x in enumerate(bat["module_centers_x_m"]):
        box(f"ES01_battery_module_{k}", tuple(bat["module_size_m"]),
            (x, bat["offset_y_m"], bat["offset_z_m"]), col, "battery_module",
            parent=par, bevel=0.04)
        box(f"ES01_battery_mount_{k}", (0.9, 0.14, 0.25),
            (x, 0.0, -1.08), col, "alu_alloy", parent=par)
        # status / connector panels
        box(f"ES01_battery_connector_{k}", (0.25, 0.35, 0.2),
            (x, 0.5, bat["offset_z_m"] + 0.42), col, "instrument_gray",
            parent=par)

    # PMAD boxes (above truss)
    for k, x in enumerate(pmad["centers_x_m"]):
        box(f"PM01_pmad_box_{k}", tuple(pmad["box_size_m"]),
            (x, 0.0, pmad["offset_z_m"]), col, "alu_alloy", parent=par, bevel=0.04)
        box(f"PM01_pmad_mount_{k}", (0.9, 0.14, 0.25), (x, 0.0, 1.08), col,
            "alu_alloy", parent=par)
        # DC distribution terminals
        for j in range(2):
            box(f"PM01_terminal_{k}_{j}", (0.16, 0.25, 0.2),
                (x, 0.35 if j == 0 else -0.35, pmad["offset_z_m"] + 0.44), col,
                "instrument_gray", parent=par)

    # Electrical junction boxes along truss
    for k, x in enumerate((-8.0, 4.5, 8.0, 12.0, 16.0)):
        box(f"PM01_junction_box_{k}", (0.55, 0.45, 0.40), (x, 0.0, 1.28), col,
            "instrument_gray", parent=par, bevel=0.02)

    # High-voltage DC distribution bus conduits
    cyl("PM01_hv_bus_top", 0.055, 40.0, (0.0, 0.30, 1.32), col, "alu_alloy",
        axis="X", parent=par, segments=12)
    cyl("PM01_hv_bus_bottom", 0.055, 6.0, (0.3, 0.0, -1.10), col, "alu_alloy",
        axis="X", parent=par, segments=10)
    # conduit from PMAD to thruster region (conceptual distribution path)
    line("PM01_bus_to_ep", (2.2, 0.30, 1.32), (22.0, 0.30, 1.32), 0.05, col,
         "cable_black", parent=par)
    line("PM01_bus_to_reactor", (2.2, -0.30, 1.32), (20.4, -1.5, 0.0), 0.045,
         col, "cable_black", parent=par)
    # solar input harness (from solar wing roots region to PMAD)
    for side in (1, -1):
        line(f"PM01_solar_harness_{'L' if side>0 else 'R'}",
             (-10.5, side * 1.3, 0.2), (-4.0, side * 0.5, 1.3), 0.04, col,
             "cable_black", parent=par)


def build_thermal_system():
    col = "10_THERMAL_SYSTEM"
    par = SEC["SEC_thermal"]
    # Reactor/PC to radiator thermal transport loops (external representation)
    for side in (1, -1):
        line(f"TH01_hot_leg_{'L' if side>0 else 'R'}",
             (21.6, side * 1.45, 0.0), (21.4, side * 1.30, 0.25), 0.07, col,
             "titanium", parent=par)
    # thermal interface plates at radiator roots
    for side in (1, -1):
        box(f"TH01_interface_plate_{'L' if side>0 else 'R'}", (0.5, 0.35, 0.25),
            (21.3, side * 1.25, 0.2), col, "titanium", parent=par, bevel=0.02)


def build_labels():
    col = "13_LABELS_AND_ANNOTATIONS"
    par = SEC["SEC_labels"]
    Z = 12.0
    labels = [
        # (id + name, anchor_x, row, target(x,y,z))
        ("AN-01\nHIGH-GAIN DISH", -32.0, 0, (-29.5, 0.0, 1.0)),
        ("PB-01\nPAYLOAD BUS", -27.0, 1, (-25.2, 1.0, 1.4)),
        ("AV-01\nAVIONICS MODULE", -22.0, 0, (-23.4, 1.25, 0.5)),
        ("SA-01\nSOLAR ARRAYS", -17.0, 1, (-15.0, 3.0, 0.2)),
        ("PM-01\nPOWER MGMT & DIST", -12.0, 0, (-2.8, 0.5, 1.45)),
        ("ES-01\nENERGY STORAGE", -7.0, 1, (0.3, 0.5, -1.45)),
        ("TR-01\nMAIN TRUSS", -2.0, 0, (2.0, 1.1, 1.1)),
        ("RD-01\nRADIATOR ASSY", 3.0, 1, (14.0, -5.0, 0.2)),
        ("PT-01\nPROPELLANT TANKS", 8.0, 0, (19.4, 0.78, 0.5)),
        ("PCS-01\nPOWER CONDITIONING", 13.0, 1, (20.4, -1.5, 0.4)),
        ("PC-01\nPOWER CONVERSION", 18.0, 0, (22.0, 1.75, 0.4)),
        ("SH-01\nSHIELDING ASSY", 23.0, 1, (23.3, 1.9, 0.5)),
        ("R-01\nREACTOR MODULE", 28.0, 0, (26.2, 0.85, 1.2)),
        ("EP-01\nELECTRIC PROPULSION", 33.0, 1, (28.9, 2.55, 0.5)),
        ("NTP-01\nOPTIONAL NTP", 38.0, 0, (34.0, 0.85, 0.6)),
    ]
    row_y = {0: 13.8, 1: 16.6}
    for i, (name, ax, row, target) in enumerate(labels):
        ay = row_y[row]
        text_obj(f"LABEL_{name.split(chr(10))[0]}", name, (ax, ay, Z), 0.52, col,
                 "annotation", align_x="CENTER", align_y="CENTER", parent=par,
                 line_spacing=1.05)
        # leader line from below label to component
        line(f"LABEL_leader_{i}", (ax, ay - 1.15, Z - 0.2), target, 0.028, col,
             "annotation_line", parent=par)

    # Engineering title block
    title = ("PROJECT: HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE\n"
             "DESIGN CLASS: CONCEPTUAL SPACECRAFT\n"
             "REFERENCE ARCHITECTURE: KODECHARYA\n"
             "PRIMARY MODEL: BLENDER    PARAMETRIC CAD: OPENSCAD\n"
             "UNITS: METRIC    MODEL STATUS: CONCEPTUAL DESIGN")
    text_obj("TITLE_BLOCK", title, (-40.5, -13.2, Z), 0.62, col, "annotation",
             align_x="LEFT", align_y="TOP", parent=par, line_spacing=1.15)

    # Legend (two columns)
    legend_left = ("LEGEND / COMPONENT REGISTER\n"
                   "R-01  Nuclear Reactor Module\n"
                   "SH-01 Radiation Shielding Assembly\n"
                   "PC-01 Power Conversion System\n"
                   "PCS-01 Power Conditioning Electronics\n"
                   "RD-01 Thermal Radiator Assembly\n"
                   "TR-01 Main Structural Truss\n"
                   "SA-01 Solar Array Assembly")
    legend_right = ("PB-01 Payload Bus\n"
                    "AV-01 Avionics Module\n"
                    "EP-01 Electric Propulsion Assembly\n"
                    "NTP-01 Optional Nuclear Thermal Propulsion\n"
                    "PM-01 Power Management System\n"
                    "ES-01 Energy Storage System\n"
                    "AN-01 High-Gain Dish Antenna\n"
                    "PT-01 Electric Propellant Tank Set")
    text_obj("LEGEND_LEFT", legend_left, (14.0, -13.2, Z), 0.55, col, "annotation",
             align_x="LEFT", align_y="TOP", parent=par, line_spacing=1.12)
    text_obj("LEGEND_RIGHT", legend_right, (29.0, -13.2, Z), 0.55, col, "annotation",
             align_x="LEFT", align_y="TOP", parent=par, line_spacing=1.12)

    # Dimension indicators
    def dim_line(name, x1, x2, y, label):
        line(f"DIM_{name}_line", (x1, y, Z), (x2, y, Z), 0.03, col,
             "annotation_line", parent=par)
        line(f"DIM_{name}_tick_l", (x1, y - 0.45, Z), (x1, y + 0.45, Z), 0.03, col,
             "annotation_line", parent=par)
        line(f"DIM_{name}_tick_r", (x2, y - 0.45, Z), (x2, y + 0.45, Z), 0.03, col,
             "annotation_line", parent=par)
        text_obj(f"DIM_{name}_label", label, ((x1 + x2) / 2, y + 0.75, Z), 0.58,
                 col, "annotation", parent=par)

    dim_line("truss", -22.0, 22.0, -19.2, "TRUSS LENGTH 44.0 m")
    dim_line("overall", -29.0, 29.0, -21.8,
             "OVERALL STRUCTURAL LENGTH ~58.0 m  (REFERENCE)")


def setup_cameras():
    col = "14_LIGHTING_AND_CAMERAS"
    cams = [
        ("CAM_hero", (58, 58, 36), (0, 0, 0), 38, None),
        ("CAM_top", (0, 0, 110), (0, 0, 0), 42, (0, 0, 0)),
        ("CAM_side", (0, -95, 0), (0, 0, 0), 42, None),
        ("CAM_front", (95, 0, 0), (0, 0, 0), 42, None),
        ("CAM_reactor", (44, 22, 13), (25.6, 0, 0), 62, None),
        ("CAM_radiator", (34, 34, 22), (15, 0, 0), 46, None),
        ("CAM_solar", (-6, 26, 17), (-10.5, 0, 0), 52, None),
        ("CAM_payload", (-48, 24, 14), (-25.8, 0, 0), 58, None),
        ("CAM_ep", (50, 22, 13), (28.6, 0, 0), 60, None),
        ("CAM_power", (8, 38, 30), (-2, 0, 0), 48, None),
        ("CAM_thermal", (30, 42, 28), (12, 0, 0), 46, None),
        ("CAM_truss", (9, 12, 7), (0, 0, 0), 50, None),
        ("CAM_exploded", (74, 70, 46), (3, 0, 0), 36, None),
        ("CAM_ntp", (56, 46, 22), (34, 8.5, 0), 46, None),
        ("CAM_annotated", (0, 0, 110), (0, 0, 0), 42, (0, 0, 0)),
    ]
    for name, loc, target, lens, rot in cams:
        camera(name, loc, target, lens, col, rot=rot)


def save_blend(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("Saved blend:", path)


def main(argv=None):
    global MAT
    scene = reset_scene()
    setup_collections()
    MAT = materials_mod.create_materials()
    make_section_empties()

    build_truss()
    build_reactor()
    build_radiator()
    build_solar()
    build_payload()
    build_antenna_sensors()
    build_propulsion_electric()
    build_propulsion_ntp()
    build_power_system()
    build_thermal_system()
    build_labels()

    # V2 detail pass: LOD 2/3 mechanical components and detail cameras.
    import detail_pass
    detail_pass.apply(sys.modules[__name__], CFG, MAT, COLL, SEC)

    render_settings.setup_lighting(scene, COLL["14_LIGHTING_AND_CAMERAS"])
    render_settings.setup_render(scene, 1280, 720, 32)
    setup_cameras()
    scene.camera = bpy.data.objects.get("CAM_hero")

    # LOD tag for all base (V1) objects that were not created by the detail pass.
    for ob in bpy.data.objects:
        if "lod" not in ob:
            ob["lod"] = 1

    # Set default label collection hidden for clean renders; render script toggles it.
    COLL["13_LABELS_AND_ANNOTATIONS"].hide_render = True

    out = os.path.join(HERE, "hybrid_spacecraft.blend")
    save_blend(out)

    # Summary
    n_obj = len([o for o in bpy.data.objects if o.type == "MESH"])
    print("BUILD_OK mesh_objects=", n_obj, "total_objects=", len(bpy.data.objects))
    for name in CFG["collections"]:
        c = COLL[name]
        print("  COLL", name, "objects=", len(c.objects), "hide_render=", c.hide_render)


if __name__ == "__main__":
    main()
