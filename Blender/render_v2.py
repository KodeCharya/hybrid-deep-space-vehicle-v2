"""Render V2 engineering close-ups and cutaways from the V2 blend file.

Run:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_v2.py
Add -- --only hero,reactor_cutaway to render selected views.
Output: Renders/v2/
"""
import os
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Renders", "v2")
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
LABELS = bpy.data.collections["13_LABELS_AND_ANNOTATIONS"]
NTP = bpy.data.collections["08_NUCLEAR_THERMAL_PROPULSION"]

EMPTY_BASE = {ob.name: Vector(ob.location) for ob in bpy.data.objects if ob.type == "EMPTY"}
SECTION_EMPTIES = [ob for ob in bpy.data.objects if ob.type == "EMPTY" and "explode_offset" in ob]
WING_EMPTIES = [ob for ob in bpy.data.objects if ob.type == "EMPTY" and "explode_local_y" in ob]
CUTAWAY_HIDE = [ob for ob in bpy.data.objects if ob.get("cutaway_hide")]


def reset_state():
    LABELS.hide_render = True
    NTP.hide_render = True
    for ob in SECTION_EMPTIES:
        ob.location = EMPTY_BASE[ob.name]
    for ob in WING_EMPTIES:
        ob.location = EMPTY_BASE[ob.name]
        ob.scale = (1.0, 1.0, 1.0)
    for ob in CUTAWAY_HIDE:
        ob.hide_render = False


def set_exploded(on):
    for ob in SECTION_EMPTIES:
        if on:
            off = ob["explode_offset"]
            ob.location = EMPTY_BASE[ob.name] + Vector((off[0], off[1], off[2]))
        else:
            ob.location = EMPTY_BASE[ob.name]
    for ob in WING_EMPTIES:
        base = EMPTY_BASE[ob.name]
        sign = 1.0 if base.y >= 0 else -1.0
        f = ob["explode_local_y"] if on else 0.0
        ob.location = Vector((base.x, base.y + sign * f, base.z))


def set_cutaway(on):
    for ob in CUTAWAY_HIDE:
        ob.hide_render = on


def render(name, cam, res=(1280, 720), samples=24):
    scene.camera = bpy.data.objects[cam]
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass
    path = os.path.join(OUT, name + ".png")
    scene.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} -> {path} ({time.time()-t:.1f}s)")


def main():
    only = None
    argv = sys.argv
    if "--" in argv:
        args = argv[argv.index("--") + 1:]
        for i, a in enumerate(args):
            if a == "--only" and i + 1 < len(args):
                only = set(args[i + 1].split(","))

    def want(n):
        return only is None or n in only

    if want("hero"):
        reset_state()
        render("v2_hero", "CAM_hero_v2", (1600, 900), 32)
    if want("reactor_cutaway"):
        reset_state()
        set_cutaway(True)
        render("v2_reactor_cutaway", "CAM_reactor_cutaway", (1600, 900), 28)
    if want("brayton"):
        reset_state()
        render("v2_brayton_detail", "CAM_brayton_detail")
    if want("ep"):
        reset_state()
        render("v2_ep_cluster_cutaway", "CAM_ep_cluster_cutaway")
    if want("radiator"):
        reset_state()
        render("v2_radiator_loop", "CAM_radiator_loop")
    if want("solar"):
        reset_state()
        render("v2_solar_detail", "CAM_solar_detail")
    if want("truss"):
        reset_state()
        render("v2_truss_joint", "CAM_truss_joint")
    if want("payload"):
        reset_state()
        render("v2_payload_detail", "CAM_payload_detail")
    if want("exploded"):
        reset_state()
        set_exploded(True)
        NTP.hide_render = False
        render("v2_exploded", "CAM_exploded", (1600, 900), 28)
    if want("annotated"):
        reset_state()
        LABELS.hide_render = False
        render("v2_annotated_top", "CAM_annotated", (1920, 1080), 28)
    if want("ntp"):
        reset_state()
        NTP.hide_render = False
        sec_ntp = bpy.data.objects["SEC_ntp"]
        sec_ntp.location = EMPTY_BASE["SEC_ntp"] + Vector((0.0, 14.0, 0.0))
        render("v2_optional_ntp", "CAM_ntp")
    reset_state()
    print("V2_RENDERS_DONE")


if __name__ == "__main__":
    main()
