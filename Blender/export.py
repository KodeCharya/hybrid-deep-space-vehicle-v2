"""Export the assembled spacecraft to STL, OBJ and glTF from the .blend.

Run:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/export.py
"""
import os
import sys
import bpy

# Blender's bundled Python does not add the user site-packages by default.
# The glTF exporter needs numpy; add the user site path when it exists.
for _p in (os.path.expanduser("~/.local/lib/python3.14/site-packages"),
           "/usr/local/lib/python3.14/dist-packages"):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORTS = os.path.join(ROOT, "Exports")

SKIP_COLLECTIONS = {"13_LABELS_AND_ANNOTATIONS", "08_NUCLEAR_THERMAL_PROPULSION"}


def select_exportables():
    bpy.ops.object.select_all(action="DESELECT")
    count = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        if any(c.name in SKIP_COLLECTIONS for c in ob.users_collection):
            continue
        ob.select_set(True)
        count += 1
    return count


def main():
    os.makedirs(os.path.join(EXPORTS, "STL"), exist_ok=True)
    os.makedirs(os.path.join(EXPORTS, "OBJ"), exist_ok=True)
    os.makedirs(os.path.join(EXPORTS, "glTF"), exist_ok=True)

    n = select_exportables()
    print("Selected meshes:", n)

    glb = os.path.join(EXPORTS, "glTF", "hybrid_spacecraft.glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True,
                                  export_apply=True)
        print("EXPORTED", glb)
    except Exception as e:
        print("GLTF_EXPORT_FAILED", repr(e))

    obj = os.path.join(EXPORTS, "OBJ", "hybrid_spacecraft.obj")
    try:
        try:
            bpy.ops.wm.obj_export(filepath=obj, export_selected_objects=True,
                                  apply_modifiers=True, export_materials=True)
        except TypeError:
            bpy.ops.wm.obj_export(filepath=obj, export_selected_objects=True)
        print("EXPORTED", obj)
    except Exception as e:
        print("OBJ_EXPORT_FAILED", repr(e))

    stl = os.path.join(EXPORTS, "STL", "hybrid_spacecraft_blender.stl")
    try:
        try:
            bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True,
                                  apply_modifiers=True)
        except TypeError:
            bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True)
        print("EXPORTED", stl)
    except Exception as e:
        print("STL_EXPORT_FAILED", repr(e))
    print("EXPORT_DONE")


if __name__ == "__main__":
    main()
