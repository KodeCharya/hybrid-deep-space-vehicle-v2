"""Verify the V2 Blender model and write Validation/blender_model_stats.json.

Run:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/verify_v2.py
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "Validation")
os.makedirs(OUT_DIR, exist_ok=True)

objs = list(bpy.data.objects)
meshes = [o for o in objs if o.type == "MESH"]
cams = [o.name for o in objs if o.type == "CAMERA"]
mats = [m.name for m in bpy.data.materials]

collections = {}
for c in bpy.data.collections:
    collections[c.name] = dict(objects=len(c.objects), hide_render=bool(c.hide_render))

lod_counts = {}
sub_counts = {}
for o in meshes:
    lv = int(o.get("lod", 1))
    lod_counts[str(lv)] = lod_counts.get(str(lv), 0) + 1
    sub = o.get("subsystem", "")
    if sub:
        sub_counts[sub] = sub_counts.get(sub, 0) + 1

# bounding box of the full model (world space) using object bound_box corners
import mathutils
mins = [1e9, 1e9, 1e9]
maxs = [-1e9, -1e9, -1e9]
for o in meshes:
    if o.hide_render:
        continue
    for corner in o.bound_box:
        wc = o.matrix_world @ mathutils.Vector(corner)
        for k in range(3):
            mins[k] = min(mins[k], wc[k])
            maxs[k] = max(maxs[k], wc[k])

total_polys = sum(len(o.data.polygons) for o in meshes if o.type == "MESH")
total_verts = sum(len(o.data.vertices) for o in meshes if o.type == "MESH")

stats = dict(
    blend_file="Blender/hybrid_spacecraft.blend",
    object_counts=dict(total=len(objs), mesh=len(meshes), cameras=len(cams),
                       empties=sum(1 for o in objs if o.type == "EMPTY"),
                       lights=sum(1 for o in objs if o.type == "LIGHT"),
                       curves=sum(1 for o in objs if o.type == "FONT")),
    mesh_polygons=total_polys,
    mesh_vertices=total_verts,
    materials=len(mats),
    collection_count=len(collections),
    collections=collections,
    lod_counts=lod_counts,
    subsystem_object_counts=sub_counts,
    detail_object_count=sum(v for k, v in lod_counts.items() if k in ("2", "3")),
    cameras=cams,
    model_bbox_m=dict(min=[round(v, 3) for v in mins], max=[round(v, 3) for v in maxs]),
    checks=dict(
        has_15_collections=bool(len(collections) == 15),
        mesh_over_2500=bool(len(meshes) >= 2500),
        has_lod1_lod2_lod3=bool(all(k in lod_counts for k in ("1", "2", "3"))),
        has_detail_cameras=bool(all(c in cams for c in ("CAM_hero_v2", "CAM_brayton_detail",
                                                        "CAM_ep_cluster_cutaway", "CAM_radiator_loop"))),
        labels_hidden=bool(collections.get("13_LABELS_AND_ANNOTATIONS", {}).get("hide_render")),
        ntp_hidden=bool(collections.get("08_NUCLEAR_THERMAL_PROPULSION", {}).get("hide_render")),
    ),
)

out = os.path.join(OUT_DIR, "blender_model_stats.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)
print("WROTE", out)
print("VERIFY_V2 objects=%d mesh=%d lod=%s cameras=%d polys=%d" %
      (len(objs), len(meshes), lod_counts, len(cams), total_polys))
print("VERIFY_V2 checks:", stats["checks"])
print("VERIFY_V2 bbox:", stats["model_bbox_m"])
if not all(stats["checks"].values()):
    print("VERIFY_V2: SOME CHECKS FAILED")
    sys.exit(1)
print("VERIFY_V2: ALL CHECKS PASSED")
