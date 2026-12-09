"""Import every generated V4 STL in Blender and check for open/non-manifold edges."""

import bpy
import bmesh
import glob
import os


ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scaled_prototype_v4")
failures = []

for path in sorted(glob.glob(os.path.join(ROOT, "*.stl"))):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.wm.stl_import(filepath=path)
    objects = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
    non_manifold = 0
    triangles = 0
    for obj in objects:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        non_manifold += sum(1 for edge in bm.edges if not edge.is_manifold)
        triangles += len(bm.faces)
        bm.free()

    reference_only = "REFERENCE_ONLY" in os.path.basename(path)
    status = "REFERENCE" if reference_only else (
        "PASS" if objects and triangles > 0 and non_manifold == 0 else "FAIL"
    )
    print(
        f"STL_CHECK {status} {os.path.basename(path)}: "
        f"objects={len(objects)} triangles={triangles} non_manifold_edges={non_manifold}"
    )
    if status == "FAIL":
        failures.append(os.path.basename(path))

if failures:
    raise RuntimeError("STL validation failed: " + ", ".join(failures))

print(
    f"STL_VALIDATION_COMPLETE files={len(glob.glob(os.path.join(ROOT, '*.stl')))} "
    "printable_failures=0 (REFERENCE_ONLY assembly excluded)"
)
