"""LOD control helper for the V2 Blender model.

Usage:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/lod_control.py -- --lod 2

Hides all objects with custom property `lod` greater than the given level
(3 = show everything [default], 2 = hide LOD 3 detail parts, 1 = hide LOD 2+3).
Writes a summary to Validation/lod_report.json.
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

argv = sys.argv
level = 3
if "--" in argv:
    args = argv[argv.index("--") + 1:]
    for i, a in enumerate(args):
        if a == "--lod" and i + 1 < len(args):
            level = int(args[i + 1])

counts = {}
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    lod = int(ob.get("lod", 1))
    hidden = lod > level
    ob.hide_render = hidden if lod > 1 else ob.hide_render
    ob.hide_viewport = hidden
    counts[str(lod)] = counts.get(str(lod), 0) + 1

report = dict(level=level, lod_counts=counts,
              visible_meshes=sum(1 for ob in bpy.data.objects
                                 if ob.type == "MESH" and not ob.hide_render))
os.makedirs(os.path.join(ROOT, "Validation"), exist_ok=True)
out = os.path.join(ROOT, "Validation", "lod_report.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("LOD_CONTROL", report, "->", out)
