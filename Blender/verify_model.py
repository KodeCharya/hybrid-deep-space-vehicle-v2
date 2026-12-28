"""Geometry and configuration consistency checks for the spacecraft model.

Run:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/verify_model.py
Writes Configuration/validation_report.txt
"""
import json
import os
import re

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

with open(os.path.join(ROOT, "Configuration", "spacecraft_parameters.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)
with open(os.path.join(ROOT, "Configuration", "component_registry.json"), "r", encoding="utf-8") as f:
    REG = json.load(f)

lines = []
fails = []


def check(name, cond, detail=""):
    status = "PASS" if cond else "FAIL"
    if not cond:
        fails.append(name)
    lines.append(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def world_bbox(pred):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    n = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not pred(ob):
            continue
        for c in ob.bound_box:
            p = ob.matrix_world @ Vector(c)
            mn.x = min(mn.x, p.x); mn.y = min(mn.y, p.y); mn.z = min(mn.z, p.z)
            mx.x = max(mx.x, p.x); mx.y = max(mx.y, p.y); mx.z = max(mx.z, p.z)
        n += 1
    return mn, mx, n


def in_coll(ob, names):
    return any(c.name in names for c in ob.users_collection)


# ---- 1. Collections ----
for cname in CFG["collections"]:
    c = bpy.data.collections.get(cname)
    check(f"collection {cname} exists", c is not None,
          f"{len(c.objects) if c else 0} objects")
    if c:
        check(f"collection {cname} not empty", len(c.objects) > 0)

# ---- 2. Component registry IDs present ----
all_names = [o.name for o in bpy.data.objects]
for comp in REG["components"]:
    prefix = comp["id"].replace("-", "")
    present = any(n.startswith(prefix + "_") for n in all_names)
    check(f"registry {comp['id']} ({comp['name']}) present", present, f"prefix {prefix}_")

# ---- 3. Object counts ----
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
lines.append(f"INFO mesh_objects={len(mesh_objs)} total_objects={len(bpy.data.objects)}")

rd_panels = [n for n in all_names if re.match(r"RD01_[LR]_panel_", n)]
solar_cells = [n for n in all_names if re.match(r"SA01_[LR][01]_cell_", n)]
ion_bodies = [n for n in all_names if re.match(r"EP01_ion_\d+_body", n)]
hall_bodies = [n for n in all_names if re.match(r"EP01_hall_\d+_body", n)]
check("radiator panel count = 24 (2 wings x 6 x 2)", len(rd_panels) == 24, str(len(rd_panels)))
check("solar cell segment count = 48 (4 wings x 4 x 3)", len(solar_cells) == 48, str(len(solar_cells)))
check("ion thruster bodies = 6", len(ion_bodies) == 6, str(len(ion_bodies)))
check("Hall thruster bodies = 4", len(hall_bodies) == 4, str(len(hall_bodies)))
check("solar wing empties = 4",
      len([o for o in bpy.data.objects if o.type == "EMPTY" and o.name.startswith("SA01_wing_empty")]) == 4)
check("radiator wing empties = 2",
      len([o for o in bpy.data.objects if o.type == "EMPTY" and o.name.startswith("RD01_wing_empty")]) == 2)
check("NTP collection hidden by default",
      bpy.data.collections["08_NUCLEAR_THERMAL_PROPULSION"].hide_render is True)
check("labels collection hidden by default",
      bpy.data.collections["13_LABELS_AND_ANNOTATIONS"].hide_render is True)

# ---- 4. Radiator area check ----
rd = CFG["radiator"]
area = rd["wing_count"] * rd["wing_length_x_m"] * rd["wing_span_y_m"]
lines.append(f"INFO radiator nominal area = {area:.1f} m2 (target {rd['area_target_m2']} m2)")
check("radiator area matches 260 m2 target", abs(area - rd["area_target_m2"]) < 0.01, f"{area} m2")
expected_area = CFG["overall"]["nominal_power_kwe"] / 100.0 * rd["area_per_100kwe_m2"]
check("radiator area follows article ratio (130 m2/100 kWe @200 kWe)",
      abs(area - expected_area) < 0.01, f"{expected_area} m2")

# ---- 5. Overall extents (exportable meshes, deployed, NTP excluded) ----
skip = {"13_LABELS_AND_ANNOTATIONS", "08_NUCLEAR_THERMAL_PROPULSION"}


def is_structural(o):
    if in_coll(o, skip):
        return False
    if o.name.startswith("AN01_feed"):
        return False
    if "exhaust_direction" in o.name:
        return False
    return True


mn, mx, n = world_bbox(is_structural)
lines.append(f"INFO structural bbox X[{mn.x:.2f}, {mx.x:.2f}] Y[{mn.y:.2f}, {mx.y:.2f}] Z[{mn.z:.2f}, {mx.z:.2f}] ({n} meshes; antenna feed and exhaust direction indicators excluded)")
span = mx.x - mn.x
check("overall structural length approx 58 m (design -29..+29 m)", 57.0 <= span <= 60.5, f"X span {span:.2f} m")

# ---- 6. Section ordering along X ----
def xrange(prefix):
    r = [n for n in all_names if n.startswith(prefix)]
    obs = [bpy.data.objects[n] for n in r]
    xs = []
    for ob in obs:
        if ob.type == "MESH":
            for c in ob.bound_box:
                xs.append((ob.matrix_world @ Vector(c)).x)
    return (min(xs), max(xs)) if xs else (None, None)

px = xrange("PB01_bus_shell")
px_all = xrange("PB01_")
tx = xrange("TR01_longeron")
shx = xrange("SH01_shield_disc")
cx = xrange("R01_reactor_casing")
epx = xrange("EP01_ion_")
lines.append(f"INFO X ranges: payload shell {px} (incl. caps {px_all}), truss longerons {tx}, shield {shx}, reactor casing {cx}, ion thrusters {epx}")
check("payload bus is at the -X end (before truss)", px[1] <= tx[0] + 0.05, f"{px[1]:.2f} <= {tx[0]:.2f} (interface cone mates into ring by {px_all[1]-tx[0]:.2f} m)")
check("reactor/shield at +X end (after truss)", shx[0] >= tx[1] - 0.05, f"{shx[0]:.2f} >= {tx[1]:.2f}")
check("reactor casing aft of shield", cx[0] > shx[1], f"{cx[0]:.2f} > {shx[1]:.2f}")
check("ion thrusters forward of reactor casing", epx[0] >= cx[1] - 0.6, f"{epx[0]:.2f} vs {cx[1]:.2f}")

# ---- 7. Deployable wing clearances (no overlap with radiator/solar) ----
def yspan_and_xrange(name_prefix):
    xs = []
    ys = []
    for n in all_names:
        if not n.startswith(name_prefix):
            continue
        ob = bpy.data.objects[n]
        if ob.type != "MESH":
            continue
        for c in ob.bound_box:
            p = ob.matrix_world @ Vector(c)
            xs.append(p.x); ys.append(p.y)
    return (min(xs), max(xs)), (min(ys), max(ys))

rd_x, rd_y = yspan_and_xrange("RD01_")
sa_x, sa_y = yspan_and_xrange("SA01_")
lines.append(f"INFO radiator X{rd_x} Y{rd_y}; solar X{sa_x} Y{sa_y}")
check("radiator and solar wings do not overlap in X", rd_x[0] > sa_x[1],
      f"radiator min X {rd_x[0]:.2f} > solar max X {sa_x[1]:.2f}")

# ---- 8. JSON <-> OpenSCAD parameter sync ----
gp = os.path.join(ROOT, "OpenSCAD", "global_parameters.scad")
with open(gp, "r", encoding="utf-8") as f:
    gp_txt = f.read()
expected = {
    "OVERALL__TRUSS_LENGTH_M": int(CFG["overall"]["truss_length_m"] * 1000),
    "RADIATOR__WING_LENGTH_X_M": int(CFG["radiator"]["wing_length_x_m"] * 1000),
    "RADIATOR__WING_SPAN_Y_M": int(CFG["radiator"]["wing_span_y_m"] * 1000),
    "REACTOR__CENTER_X_M": int(CFG["reactor"]["center_x_m"] * 1000),
    "SOLAR__WING_LENGTH_X_M": int(CFG["solar"]["wing_length_x_m"] * 1000),
    "PAYLOAD__CENTER_X_M": int(CFG["payload"]["center_x_m"] * 1000),
}
for k, v in expected.items():
    m = re.search(rf"{k}\s*=\s*(-?\d+)", gp_txt)
    ok = bool(m) and int(m.group(1)) == v
    check(f"OpenSCAD sync {k} = {v} mm", ok, f"found {m.group(1) if m else 'missing'}")

# ---- 9. Blender settings ----
scene = bpy.context.scene
check("Blender unit scale = metric 1.0",
      scene.unit_settings.system == "METRIC" and abs(scene.unit_settings.scale_length - 1.0) < 1e-6)
check("energy/engines/cameras: 15 cameras present",
      len([o for o in bpy.data.objects if o.type == "CAMERA"]) == 15)

# ---- Write report ----
report_path = os.path.join(ROOT, "Configuration", "validation_report.txt")
lines.append("")
lines.append("RESULT: " + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
with open(report_path, "w", encoding="utf-8") as f:
    f.write("HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE - MODEL VALIDATION REPORT\n")
    f.write("=" * 70 + "\n\n")
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
print("Report written:", report_path)
