"""Sweep the moving helmet in the upper-chest bind space to tailor a rigid-edge collar with clearance."""
import bpy,numpy as np,json,math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree as Tree
from pathlib import Path
src=Path(__file__).resolve().parents[2]/'Source/EX47E_NightCab'
with bpy.data.libraries.load(str(src/'EX47E_FlightSuit.blend')) as (_,lib):lib.objects=['EX47E Pilot']
suit=lib.objects[0];ref=next(m.object for m in suit.modifiers if m.type=='ARMATURE')
scene=bpy.context.scene
crew=next(o for o in scene.objects if o.type=='ARMATURE')
body=next(o for o in crew.children if o.type=='MESH');helm=bpy.data.objects['Helmet']
p=[];q=[]
for b in ref.data.bones:
    if b.name.startswith('J_Bip_') and b.name in crew.data.bones:
        p.append([*(ref.matrix_world@b.head_local),1.])
        q.append(body.matrix_world.inverted()@crew.matrix_world@crew.data.bones[b.name].head_local)
bind=Matrix(np.vstack((np.linalg.lstsq(p,q,rcond=None)[0].T,[0,0,0,1])).tolist())
import bmesh
envelope=bmesh.new();envelope.from_mesh(helm.data)
h=bmesh.ops.convex_hull(envelope,input=list(envelope.verts),use_existing_faces=False)
env_faces=[f for f in h['geom'] if isinstance(f,bmesh.types.BMFace)]
envelope.verts.index_update()
head=Tree.FromPolygons([v.co[:] for v in envelope.verts],[[v.index for v in f.verts] for f in env_faces])
assert len(env_faces)>40

ch=crew.pose.bones['J_Bip_C_UpperChest']
levels=[(1.410,.117,.100,.000),(1.427,.119,.101,.004),(1.447,.120,.102,.009),(1.468,.122,.105,.014),(1.490,.123,.108,.024),(1.507,.125,.110,.035)]
levels=[tuple((1-t)*a+t*b for a,b in zip(lo,hi)) for lo,hi in zip(levels,levels[1:]) for t in (0.,.5)]+[levels[-1]]
rows=[];radii=[];angles=[.26+(math.tau-.52)*i/71 for i in range(72)]
for z,rx,ry,drop in levels:
    rows.append([(z-drop*(.5+.5*math.cos(a))**3) for a in angles])
    radii.append([1. for a in angles])
for f in range(696,966,3):
    scene.frame_set(f)
    trans=helm.matrix_world.inverted()@crew.matrix_world@ch.matrix@ch.bone.matrix_local.inverted()@crew.matrix_world.inverted()@body.matrix_world@bind
    inv=trans.inverted()
    for i,(_,rx,ry,_) in enumerate(levels):
        for j,ang in enumerate(angles):
            u=V((rx*math.sin(ang),-ry*math.cos(ang),0));o=V((0,.002,rows[i][j]));norm=u.normalized()
            for dz in (-.003,.003,.006):
                centre=o+V((0,0,dz));origin=trans@(centre+norm*.36);end=trans@centre
                hit=head.ray_cast(origin,(end-origin).normalized(),(end-origin).length)[0]
                if hit is not None:radii[i][j]=max(radii[i][j],((inv@hit-centre).dot(norm)+.014)/u.length)
# Fill small gaps in the sampled shell and preserve a smooth envelope around the moving rim.
for i in range(len(levels)):
    for _ in range(5):
        row=radii[i];pad=np.pad(row,(2,2),mode='edge')
        radii[i]=np.maximum(row,np.convolve(pad,[.12,.23,.30,.23,.12],mode='valid')+.0004).tolist()
pattern=[[(radii[i][j]*rx*math.sin(a),.002-radii[i][j]*ry*math.cos(a),rows[i][j]) for j,a in enumerate(angles)] for i,(_,rx,ry,_) in enumerate(levels)]
(src/'FlightCollar_Pattern.json').write_text(json.dumps(pattern))
for row in pattern:
    v=np.array(row);print('SWEPT',v.min(axis=0),v.max(axis=0))
