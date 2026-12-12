"""Import the named VRM copy, shape the face and ears in bind space, and cache UV geometry."""
import addon_utils, bpy, numpy as np
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
import os

work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
work.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(ROOT / 'Base/HairSample_Female.vrm')) == {'FINISHED'}
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
body, face, hair = [bpy.data.objects[x] for x in ('Body', 'Face', 'Hair001')]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def remap(P):
    x, y, z = P.T
    u = abs(x)
    s = np.sign(x)
    Q = P.copy()
    # Narrow the eye opening with a continuous falloff into its lids, lashes and tear line.
    eye = np.exp(-((z - 1.481) / .034)**4) * smooth((-y - .037) / .018) * smooth((u - .003) / .014)
    Q[:, 2] += eye * (-.24 * (z - 1.48) + .004 * (u - .041) / .036)
    jaw = smooth((1.471 - z) / .065) * smooth((-y + .032) / .042)
    Q[:, 0] *= 1 - .068 * jaw
    # Pull the helix itself into a point. The inner bowl and lobe maintain their original root.
    ear = smooth((u - .084) / .020) * smooth((y - .001) / .014) * smooth((1.529 - z) / .023)
    tip = ear * np.exp(-((z - 1.482) / .012)**2 - ((y - .030) / .023)**2)
    Q[:, 0] += s * (.006 * ear + .081 * tip)
    Q[:, 2] += .005 * ear + .039 * tip
    Q[:, 1] += .010 * tip
    return Q


def points(o, values):
    return np.array([list(o.matrix_world @ v.co) for v in values])


def setpoints(o, values, p):
    inv = o.matrix_world.inverted()
    for v, xyz in zip(values, p):
        v.co = inv @ Vector(xyz)


for key in face.data.shape_keys.key_blocks:
    setpoints(face, key.data, remap(points(face, key.data)))
for v, k in zip(face.data.vertices, face.data.shape_keys.key_blocks[0].data):
    v.co = k.co
# An exact shared interface runs around the original face insert and scalp.
# Apply the same field on its body-side rings so the jaw/ear edit cannot open a seam.
body_coords = points(body, body.data.vertices)
setpoints(
    body, body.data.vertices, body_coords + (remap(body_coords) - body_coords) * smooth(
        (body_coords[:, 2] - 1.355) / .030)[:, None])


def delete_faces(o, ids):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in o.data.polygons:
        p.select = p.index in ids
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='FACE')
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.material_slot_remove_unused()


delete_faces(body, {p.index for p in body.data.polygons if p.material_index != 0})
# Weld index only for identifying disconnected hair locks at matching UV seams.
v = points(hair, hair.data.vertices)
parent = list(range(len(v)))


def root(i):
    while i != parent[i]:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


at = {}
for i, p in enumerate(v):
    parent[i] = at.setdefault(tuple(p.round(5)), i)
for e in hair.data.edges:
    i, j = e.vertices
    parent[root(i)] = root(j)
groups = {}
for i in range(len(v)):
    groups.setdefault(root(i), []).append(i)
cut = set()
for ids in groups.values():
    q = v[ids]
    mean = q.mean(0)
    if q[:, 2].max() > 1.655 or (abs(mean[0]) > .113 and mean[2] < 1.54): cut.update(ids)
delete_faces(hair, {p.index for p in hair.data.polygons if p.vertices[0] in cut})
# Capture geometry with the final face and ear shape for the seam-continuous mask bake.
for o, match, name in [(face, 'Face_00_SKIN', 'Face'), (body, 'Body_00_SKIN', 'Body')]:
    me = o.data
    me.calc_loop_triangles()
    tris = [t for t in me.loop_triangles if match in me.materials[t.material_index].name]
    uv = me.uv_layers.active.data
    np.savez(work / (name + 'Skin.npz'),
             v=points(o, me.vertices),
             tr=[tuple(t.vertices) for t in tris],
             uv=[[tuple(uv[j].uv) for j in t.loops] for t in tris])
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'prepared.blend'))
