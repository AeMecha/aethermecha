"""Small wet marks follow the pilot's actual jacket and harness surface during the insert."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
bpy.ops.import_scene.fbx(filepath=str(source/'SM_Line_SealedHull.fbx'),use_anim=False)
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
v=[o.matrix_world@p.co for p in o.data.vertices]
body=[p for p in o.data.polygons if o.material_slots[p.material_index].name.startswith(('JayRef_','Fabric','Sleeve'))]
tree=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in body])
def front(x,z):
    hit=tree.ray_cast(Vector((x/100,.65,z/100)),Vector((0,-1,0)),1.1)[0]
    return -(hit.y*100+.14) if hit is not None else -19.
for num,(cx,cz) in enumerate(((8.,304.),(-8.,315.))):
    rand=np.random.default_rng(1000+num)
    spots=[(0.,0.,4.6,5.1,0.)]+[(rand.normal(0,3.5),rand.normal(-1.1,3.6),rand.uniform(.27,1.12),rand.uniform(.37,1.24),rand.uniform(.012,.16)) for _ in range(49)]
    frames=[];faces=[];angle=np.arange(34)*2*np.pi/34
    for f in range(24):
        parts=[]
        for j,(dx,dz,rx,rz,delay) in enumerate(spots):
            u=max(0.,f/24.-delay)
            grow=max(.001,1-np.exp(-u*(12. if j==0 else 26.)))
            r=1.+.13*np.sin(3*angle+j)+.08*np.sin(7*angle+.3*j)+.045*np.cos(11*angle+j)
            rows=[]
            for ring in (.002,.34,.70,1.):
                x=cx+dx+grow*ring*r*rx*np.cos(angle)
                z=cz+dz+grow*ring*r*rz*np.sin(angle)-min(.6,u)*np.maximum(0.,-np.sin(angle))**6*ring*(5.4 if j==0 else .85)
                rows.extend((xx,front(xx,zz),zz) for xx,zz in zip(x,z))
            if not f:faces.extend(tuple(k+j*4*len(angle) for k in face) for face in strip(4,len(angle)))
            parts.append(np.array(rows))
        frames.append(np.concatenate(parts))
    abc('GC_LockNine_WetHarness'+str(num),frames,faces)
print('FABRIC CONTACT OK')
