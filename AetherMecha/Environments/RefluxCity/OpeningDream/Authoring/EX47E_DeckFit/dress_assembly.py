"""Dress the original animated Blender operator, retaining its original action and helmet attachment."""
import numpy as np
from mathutils import Matrix
with bpy.data.libraries.load(str(out/'EX47E_FlightSuit.blend'),link=False) as (src,lib):
    lib.objects=['EX47E Pilot']
suit=lib.objects[0]
from_rig=next(m.object for m in suit.modifiers if m.type=='ARMATURE')
to_rig=next(o for o in scene.objects if o.type=='ARMATURE')
actor=next(o for o in to_rig.children if o.type=='MESH')
# An appended but unlinked object reports an identity world matrix until evaluated.
# The original VRoid mesh has 180 degrees of local yaw relative to its armature.
scene.collection.objects.link(from_rig)
scene.collection.objects.link(suit)
bpy.context.view_layer.update()
source_local=suit.matrix_world.inverted()@from_rig.matrix_world
dest_local=actor.matrix_world.inverted()@to_rig.matrix_world
p=[];q=[]
for b in from_rig.data.bones:
    match=to_rig.data.bones.get(b.name)
    if match and b.name.startswith('J_Bip_'):
        p.append([*(source_local@b.head_local),1.])
        q.append(dest_local@match.head_local)
a=np.linalg.lstsq(p,q,rcond=None)[0]
err=np.linalg.norm(np.array(p)@a-np.array(q),axis=1)
print('ASSEMBLY SUIT REST FIT',float(err.max()),len(p),flush=True)
assert len(p)>45 and err.max()<.10
xform=Matrix(np.vstack((a.T,[0,0,0,1])).tolist())
data=suit.data.copy();data.transform(xform);data.update()
actor.vertex_groups.clear()
for vg in suit.vertex_groups:actor.vertex_groups.new(name=vg.name)
actor.data=data
assert len([v for v in data.vertices if v.groups])>.98*len(data.vertices)
# Check the elbow skin actually lies on the matching side in the destination bind pose.
for side in ('L','R'):
    name='J_Bip_'+side+'_LowerArm'
    gi=actor.vertex_groups[name].index
    samples=[v.co for v in data.vertices if any(g.group==gi and g.weight>.65 for g in v.groups)]
    anchor=dest_local@to_rig.data.bones[name].head_local
    assert samples and all(v.x*anchor.x>0 for v in samples)
bpy.data.objects.remove(suit,do_unlink=True)
if from_rig!=to_rig:bpy.data.objects.remove(from_rig,do_unlink=True)
print('ASSEMBLY SUITTED',actor.name,len(data.vertices))
