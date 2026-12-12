"""Fit clipped nails and close Jay's animated submental seam on the cinematic rig."""
from pathlib import Path
import heapq

import bmesh
import bpy
import numpy as np
from mathutils import Vector

source = Path(__file__).resolve().parents[2] / 'Source'
body = bpy.data.objects['Body']
face = bpy.data.objects['Face']
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
arm.data.pose_position = 'REST'
arm.hide_set(False)

def point(obj, i):
    return obj.matrix_world @ obj.data.vertices[i].co

def smooth(t):
    t = min(1., max(0., t))
    return t*t*(3.-2.*t)

def jaw_border(obj, count):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    edges = {e for e in mesh.edges if e.is_boundary}
    while edges:
        edge = edges.pop()
        first, current = edge.verts
        ring = [first.index]
        while current != first:
            ring.append(current.index)
            adjacent = next((e for e in current.link_edges if e in edges), None)
            if adjacent is None:
                break
            edges.remove(adjacent)
            current = adjacent.other_vert(current)
        if len(ring) == count and min(point(obj,i).z for i in ring)>1.50 and max(point(obj,i).z for i in ring)>1.70:
            mesh.free()
            return ring
    mesh.free()
    raise RuntimeError('Jaw perimeter not found on '+obj.name)

def close_jaw():
    front, back = jaw_border(face,88), jaw_border(body,176)
    f = np.array([point(face,i) for i in front])
    b = np.array([point(body,i) for i in back])
    chin = f[:,2]<1.54
    def alignment(direction, start):
        ids = (start+direction*2*np.arange(len(front)))%len(back)
        return np.linalg.norm(b[ids][chin]-f[chin],axis=1).mean()
    _, direction, start = min((alignment(d,j),d,j) for d in (1,-1) for j in range(len(back)))
    back = [back[(start+direction*k)%len(back)] for k in range(len(back))]
    shift = {}
    anchors = {}
    for j, i in enumerate(back):
        a = point(face,front[j//2])
        e = point(face,front[(j//2+1)%len(front)])
        p = a.lerp(e,.5) if j%2 else a
        strength = smooth((1.548-p.z)/.008)
        if strength:
            assert (p-point(body,i)).length<.003
            shift[i] = (p-point(body,i))*strength
            anchors[i] = strength
    adj = [[] for _ in body.data.vertices]
    for e in body.data.edges:
        i,j = e.vertices
        length = (point(body,i)-point(body,j)).length
        adj[i].append((j,length)); adj[j].append((i,length))
    heap = [(0.,i,i) for i in anchors]
    heapq.heapify(heap)
    best = {}
    inv = body.matrix_world.inverted()
    while heap:
        dist, i, seed = heapq.heappop(heap)
        if i in best or dist>=.026:
            continue
        best[i] = dist
        falloff = 1.-smooth(dist/.026)
        v = body.data.vertices[i]
        pin = falloff*anchors[seed]
        v.co = inv@(point(body,i)+shift[seed]*falloff)
        head = body.vertex_groups['J_Bip_C_Head']
        old_head = 0.
        for group in list(v.groups):
            slot = body.vertex_groups[group.group]
            if slot == head:
                old_head = group.weight
            elif slot.name.startswith('J_'):
                slot.add([i],(1.-pin)*group.weight,'REPLACE')
        head.add([i],pin+(1.-pin)*old_head,'REPLACE')
        for j,cost in adj[i]:
            if j not in best and dist+cost<.026:
                heapq.heappush(heap,(dist+cost,j,seed))
    print('Under-jaw seam',len(anchors),'perimeter vertices;',len(best),'blended.')
    for j,i in enumerate(back):
        if anchors.get(i,0)<.99999: continue
        target=point(face,front[j//2])
        if j%2: target=target.lerp(point(face,front[(j//2+1)%len(front)]),.5)
        assert (point(body,i)-target).length<2e-6 and body.vertex_groups['J_Bip_C_Head'].weight(i)>.99999

def components(ids, adjacency):
    remaining = set(ids)
    while remaining:
        start = remaining.pop()
        group = {start}
        todo = [start]
        while todo:
            other = remaining.intersection(adjacency[todo.pop()])
            group.update(other);remaining.difference_update(other);todo.extend(other)
        yield group

def clipped_nails():
    old = [o for o in bpy.context.scene.objects if o.name.endswith(' nail')]
    assert len(old)==8
    for o in old:
        bpy.data.objects.remove(o,do_unlink=True)
    adj = [set() for _ in body.data.vertices]
    for e in body.data.edges:
        i,j = e.vertices;adj[i].add(j);adj[j].add(i)
    remove = set()
    for side in ('L','R'):
        for digit in ('Thumb','Index','Middle','Ring','Little'):
            name = 'J_Bip_'+side+'_'+digit+'3'
            gi = body.vertex_groups[name].index
            weighted = [v.index for v in body.data.vertices if any(g.group==gi and g.weight>.48 for g in v.groups)]
            islands = sorted(components(weighted,adj),key=len)
            shell,pad = islands
            assert len(shell)==386 and all(adj[i]<=shell for i in shell)
            remove.update(shell)
            # Jay's original skin atlas already includes a short nail bed. The
            # separate extensions hide its rounded edge and intersect it on flexion.
            assert len(pad)>550
            print(name,'removed extension vertices',len(shell))
    assert len(remove)==3860
    mesh=bmesh.new();mesh.from_mesh(body.data);mesh.verts.ensure_lookup_table()
    bmesh.ops.delete(mesh,geom=[mesh.verts[i] for i in remove],context='VERTS')
    mesh.to_mesh(body.data);mesh.free();body.data.update()

close_jaw()
clipped_nails()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Jay_CloudPortrait.blend'),compress=True)
def join(objects, active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=active
    bpy.ops.object.join()
parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
join([o for o in parts if o!=face],body);join([body,face],face)
face.name=face.data.name='JayPreAetherMecha'
arm.select_set(True);face.select_set(True);bpy.context.view_layer.objects.active=face
assert bpy.ops.export_scene.fbx(filepath=str(source/'SK_Jay_CloudPortrait.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')=={'FINISHED'}
