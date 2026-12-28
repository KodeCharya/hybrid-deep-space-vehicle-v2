"""Render all engineering views from hybrid_spacecraft.blend.

Run:
  blender --background --factory-startup --python Blender/render_views.py
Add -- --only hero,top  to render selected views.
"""
import json
import os
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RENDERS = os.path.join(ROOT, "Renders")
DETAILS = os.path.join(RENDERS, "subsystem_details")
os.makedirs(DETAILS, exist_ok=True)

with open(os.path.join(ROOT, "Configuration", "spacecraft_parameters.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)

scene = bpy.context.scene

LABELS = bpy.data.collections["13_LABELS_AND_ANNOTATIONS"]
NTP = bpy.data.collections["08_NUCLEAR_THERMAL_PROPULSION"]

# Cache base locations of section/wing empties for stowed/exploded states.
EMPTY_BASE = {}
for ob in bpy.data.objects:
    if ob.type == "EMPTY":
        EMPTY_BASE[ob.name] = Vector(ob.location)

SECTION_EMPTIES = [ob for ob in bpy.data.objects
                   if ob.type == "EMPTY" and "explode_offset" in ob]
WING_EMPTIES = [ob for ob in bpy.data.objects
                if ob.type == "EMPTY" and "explode_local_y" in ob]
CUTAWAY_OBJECTS = [ob for ob in bpy.data.objects if ob.get("cutaway_hide")]


def reset_state():
    LABELS.hide_render = True
    NTP.hide_render = True
    for ob in SECTION_EMPTIES:
        ob.location = EMPTY_BASE[ob.name]
    for ob in WING_EMPTIES:
        ob.location = EMPTY_BASE[ob.name]
        ob.scale = (1.0, 1.0, 1.0)
    for ob in CUTAWAY_OBJECTS:
        ob.hide_render = False


def set_labels(on):
    LABELS.hide_render = not on


def set_ntp(on):
    NTP.hide_render = not on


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


def set_stowed(stowed):
    scale = CFG["solar"]["stowed_scale"] if stowed else 1.0
    for ob in WING_EMPTIES:
        ob.scale = (1.0, scale, 1.0)


def set_cutaway(on):
    for ob in CUTAWAY_OBJECTS:
        ob.hide_render = on


def render(name, cam, out_path, res=(1280, 720), samples=24):
    scene.camera = bpy.data.objects[cam]
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass
    scene.render.filepath = out_path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} -> {out_path} ({time.time()-t:.1f}s)")


def main():
    argv = sys.argv
    only = None
    if "--" in argv:
        args = argv[argv.index("--") + 1:]
        for i, a in enumerate(args):
            if a == "--only" and i + 1 < len(args):
                only = set(args[i + 1].split(","))

    def want(n):
        return only is None or n in only

    # 1 hero (wide, clean)
    if want("hero"):
        reset_state()
        render("hero_view", "CAM_hero",
               os.path.join(RENDERS, "hero_view.png"), (1600, 900), 32)

    if want("top"):
        reset_state()
        render("top_view", "CAM_top", os.path.join(RENDERS, "top_view.png"))

    if want("side"):
        reset_state()
        render("side_view", "CAM_side", os.path.join(RENDERS, "side_view.png"))

    if want("front"):
        reset_state()
        render("front_view", "CAM_front", os.path.join(RENDERS, "front_view.png"))

    if want("exploded"):
        reset_state()
        set_exploded(True)
        set_ntp(True)
        render("exploded_view", "CAM_exploded",
               os.path.join(RENDERS, "exploded_view.png"), (1600, 900), 28)

    if want("cutaway"):
        reset_state()
        set_cutaway(True)
        render("cutaway_view", "CAM_reactor",
               os.path.join(RENDERS, "cutaway_view.png"), (1600, 900), 28)

    if want("details"):
        reset_state()
        render("reactor_closeup", "CAM_reactor",
               os.path.join(DETAILS, "reactor_closeup.png"))
        reset_state()
        render("radiator_closeup", "CAM_radiator",
               os.path.join(DETAILS, "radiator_closeup.png"))
        reset_state()
        render("solar_array_closeup", "CAM_solar",
               os.path.join(DETAILS, "solar_array_closeup.png"))
        reset_state()
        render("payload_avionics_closeup", "CAM_payload",
               os.path.join(DETAILS, "payload_avionics_closeup.png"))
        reset_state()
        render("electric_propulsion_closeup", "CAM_ep",
               os.path.join(DETAILS, "electric_propulsion_closeup.png"))
        reset_state()
        render("power_distribution_architecture", "CAM_power",
               os.path.join(DETAILS, "power_distribution_architecture.png"))
        reset_state()
        render("thermal_management_architecture", "CAM_thermal",
               os.path.join(DETAILS, "thermal_management_architecture.png"))
        reset_state()
        render("structural_truss_detail", "CAM_truss",
               os.path.join(DETAILS, "structural_truss_detail.png"))

    if want("stowed"):
        reset_state()
        set_stowed(True)
        render("stowed_configuration", "CAM_hero",
               os.path.join(DETAILS, "stowed_configuration.png"))

    if want("deployed"):
        reset_state()
        set_stowed(False)
        render("deployed_configuration", "CAM_hero",
               os.path.join(DETAILS, "deployed_configuration.png"))

    if want("annotated"):
        reset_state()
        set_labels(True)
        render("annotated_top_view", "CAM_annotated",
               os.path.join(DETAILS, "annotated_top_view.png"), (1920, 1080), 28)

    if want("ntp"):
        reset_state()
        set_ntp(True)
        # Offset the optional module beside the vehicle to show it is separate.
        sec_ntp = bpy.data.objects["SEC_ntp"]
        sec_ntp.location = EMPTY_BASE["SEC_ntp"] + Vector((0.0, 14.0, 0.0))
        render("optional_ntp_module", "CAM_ntp",
               os.path.join(DETAILS, "optional_ntp_module.png"))

    reset_state()
    print("ALL_RENDERS_DONE")


if __name__ == "__main__":
    main()
