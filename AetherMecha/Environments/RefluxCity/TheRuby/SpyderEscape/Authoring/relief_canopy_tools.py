"""Build chipped enamel and branching fractured-glass ribbons directly on Unit Two's photographed hull."""
from pathlib import Path
import bpy,math,random,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=Path(__file__).resolve().parent;D=a.parent/'Source/Relief'
lib=a.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(lib)};exec(lib.read_text().split('b=Mesh()')[0],env)
env['src']=D;Mesh=env['Mesh'];bpy.ops.import_scene.fbx(filepath=str(D/'SM_Line_SealedHull.fbx'))
o=next(ob for ob in bpy.context.scene.objects if ob.type=='MESH')
v=[tuple(np.array(o.matrix_world@p.co)*[100,-100,100]) for p in o.data.vertices]
slots=[s.name.split('.')[0] for s in o.material_slots]
def tree(names):return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons if slots[p.material_index] in names],all_triangles=False)
glass=tree({'Windshield'});shell=tree({'Graphite','Steel','Porcelain','CabSatin','CabAbsorber','Rubber','Stripe','Chrome'})
def project(bvh,x,z):
 hit,n,idx,_=bvh.ray_cast(Vector((x,-170,z)),Vector((0,1,0)),230)
 return None if hit is None else np.array(hit)
def ribbon(mesh,bvh,p,q,width,material,bias=.34):
 dx,dz=q-p;mag=math.hypot(dx,dz)
 if mag<.011:return
 side=width*.5*np.array([-dz,dx])/mag
 corners=[project(bvh,*pt) for pt in (p-side,q-side,q+side,p+side)]
 if any(pt is None for pt in corners) or np.ptp([pt[1] for pt in corners])>8:return
 mesh.poly([(pt+[0,-bias,0])*.01 for pt in corners],material)
rng=random.Random(9227)
# A recognition mark in oxidised amber and pale bone. The interrupted double bar
# continues along both jambs so opposite camera positions see the same machine.
paint=Mesh()
for sign in (-1,1):
 for z0,width,finish in [(303,8.4,'Ochre'),(318,3.7,'Bone')]:
  for xi in np.arange(50,94,.84):
   for zi in np.arange(0,width,.92):
    if rng.random()<(.23 if min(zi,width-zi)<1.25 else .064):continue
    x=sign*xi;z=z0+(xi-49)*.58+zi
    p=project(shell,x,z)
    if p is None or p[1]>-26:continue
    corners=[project(shell,x+sx,z+sz+sign*sx*.58) for sx,sz in ((-.48,-.52),(.48,-.52),(.48,.52),(-.48,.52))]
    if any(t is None for t in corners) or np.ptp([t[1] for t in corners])>3.3:continue
    paint.poly([(t+[0,-.32,0])*.01 for t in corners],finish)
paint.save('SM_UnitTwo_ShiftStripe')
dots=[(18.,307.),(20.,297.)];touch=[project(glass,*xy) for xy in dots];assert all(p is not None for p in touch)
groups=[Mesh() for i in range(4)]
def line(points,width,index):
 for i,(p,q) in enumerate(zip(points,points[1:])):
  p,q=np.array(p),np.array(q);w=width*(1-.58*i/max(1,len(points)-1))
  ribbon(groups[index],glass,p,q,w,'Silver');ribbon(groups[index],glass,p+[.18,0],q+[.18,0],w*.55,'Recess',.30)
for event,(cx,cz) in enumerate(dots):
 rays=[];count=12 if event==0 else 7
 for i in range(count):
  theta=(i+rng.uniform(-.20,.20))*math.tau/count
  length=rng.uniform(17,44) if event==0 else rng.uniform(9,27);a0=np.array([cx,cz]);verts=[a0]
  for j in range(1,10):
   t=j/9;angle=theta+.10*math.sin(t*3+i)+rng.uniform(-.09,.09)
   verts.append(a0+np.array([math.cos(angle),math.sin(angle)])*t*length)
  rays.append(verts);line(verts[:4],.47,0 if event==0 else 3);line(verts[3:],.30,1 if event==0 else 3)
  for k in (3,6):
   p=verts[k];aa=theta+rng.choice((-1,1))*rng.uniform(.33,.75)
   line([p,p+np.array([math.cos(aa),math.sin(aa)])*3.1,p+np.array([math.cos(aa+.12),math.sin(aa+.12)])*rng.uniform(5,12)],.21,2 if not event else 3)
 for i in range(count):
  for j in (2,4):
   if rng.random()<.42:continue
   p,q=rays[i][j],rays[(i+1)%count][j];line([p,(p+q)/2+np.array([rng.uniform(-.9,.9),rng.uniform(-1.4,1.4)]),q],.23,2 if not event else 3)
for j,m in enumerate(groups):m.save('SM_UnitTwo_Fracture'+str(j))
(D/'CanopyContact.json').write_text(json.dumps([p.tolist() for p in touch]))
print('GLASS CONTACT',touch,'MARK POLYGONS',len(paint.f))
