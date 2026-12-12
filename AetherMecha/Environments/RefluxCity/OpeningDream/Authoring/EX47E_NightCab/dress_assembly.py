"""Dress the original animated Blender operator, retaining its original action and helmet attachment."""
import numpy as np
from mathutils import Matrix
with bpy.data.libraries.load(str(out/'EX47E_FlightSuit.blend'),link=False) as (src,lib):
    lib.objects=['EX47E Pilot']
suit=lib.objects[0]
from_rig=next(m.object for m in suit.modifiers if m.type=='ARMATURE')
to_rig=next(o for o in scene.objects if o.type=='ARMATURE')
actor=next(o for o in to_rig.children if o.type=='MESH')
p=[];q=[]
for b in from_rig.data.bones:
    match=to_rig.data.bones.get(b.name)
    if match and b.name.startswith('J_Bip_'):
        p.append([*(from_rig.matrix_world@b.head_local),1.])
        q.append(actor.matrix_world.inverted()@to_rig.matrix_world@match.head_local)
a=np.linalg.lstsq(p,q,rcond=None)[0]
err=np.linalg.norm(np.array(p)@a-np.array(q),axis=1)
print('ASSEMBLY SUIT REST FIT',float(err.max()),len(p),flush=True)
assert len(p)>45 and err.max()<.10
xform=Matrix(np.vstack((a.T,[0,0,0,1])).tolist())@suit.matrix_world
data=suit.data.copy();data.transform(xform);data.update()
actor.vertex_groups.clear()
for vg in suit.vertex_groups:actor.vertex_groups.new(name=vg.name)
actor.data=data
assert len([v for v in data.vertices if v.groups])>.98*len(data.vertices)
bpy.data.objects.remove(suit,do_unlink=True)
if from_rig!=to_rig:bpy.data.objects.remove(from_rig,do_unlink=True)
print('ASSEMBLY SUITTED',actor.name,len(data.vertices))
