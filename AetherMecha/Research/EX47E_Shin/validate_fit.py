"""Check the new access cover against adjacent production modules in the original animation."""

from pathlib import Path
import sys, json, gzip
import numpy as np
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree
import bpy, math

here = Path(__file__).resolve().parent
files = here.parents[1] / "Environments/RefluxCity/OpeningDream/Source/EX47E_Industrial"
poses = json.load(gzip.open(files / "Articulation.json.gz", "rt"))


def coordinates(row):
    return (
        Matrix.Translation(Vector(row[:3]) * 0.01)
        @ Euler(tuple(math.radians(a) for a in (-row[3], -row[4], row[5])), "XYZ")
        .to_matrix()
        .to_4x4()
        @ Matrix.Diagonal(Vector((*row[6:], 1)))
    )


def reference(name):
    with bpy.data.libraries.load(str(files / "EX47E_Industrial.blend")) as (src, dst):
        dst.objects = [name]
    ob = dst.objects[0]
    bpy.context.collection.objects.link(ob)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = ev.to_mesh()
    m.calc_loop_triangles()
    verts = [Vector((v.co.x, -v.co.y, v.co.z)) for v in m.vertices]
    tree = BVHTree.FromPolygons(
        verts, [tuple(tr.vertices) for tr in m.loop_triangles], all_triangles=True
    )
    ev.to_mesh_clear()
    return tree


m = np.load(here / "BakeMesh.npz")
verts = m["vertices"] * [1, -1, 1]
faces = m["triangles"][m["material"] == list(m["names"]).index("ServiceLid")]
subverts, inv = np.unique(faces.ravel(), return_inverse=True)
faces = inv.reshape(-1, 3).tolist()
vp = [Vector(p) for p in verts[subverts]]
results = {}
for name in ("FootStarboard", "ThighStarboard"):
    tree = reference(name)
    hits = []
    closest = float("inf")
    for frame, pose in poses.items():
        tr = coordinates(pose[name]).inverted() @ coordinates(pose["ShinStarboard"])
        v = [tr @ p for p in vp]
        bb = BVHTree.FromPolygons(v, faces, all_triangles=True)
        if tree.overlap(bb):
            hits.append(frame)
        # Coarse clearance estimate from 32 uniformly indexed points; intersections are checked on all triangles.
        for p in v[:: max(1, len(v) // 32)]:
            closest = min(closest, tree.find_nearest(p)[3])
    results[name] = {
        "frames": len(poses),
        "intersecting_frames": hits,
        "minimum_sampled_clearance_mm": round(closest * 1000, 1),
    }
path = here.parents[1] / "Renders/Research/EX47E_Shin/Fit.json"
path.write_text(json.dumps(results, indent=2))
assert all(not m["intersecting_frames"] for m in results.values()), results
print(results)
