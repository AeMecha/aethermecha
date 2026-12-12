"""Extract the original glass skin, cut a star-shaped plug, and retain the original curvature."""
from pathlib import Path
import bpy,numpy as np,math,random
from mathutils import Vector
here=Path(__file__).resolve().parent
e={'__file__':str(here/'relief_canopy_tools.py')};exec((here/'relief_canopy_tools.py').read_text().split('rng=random.Random')[0],e)
Mesh,D,model,glass,project=(e[k] for k in ('Mesh','D','o','glass','project'))
center=np.array([18.,-103.,303.]);rng=random.Random(4781)
# Clip the original glass triangles along each angular wedge so the missing glass has thickness and irregular edges.
border=[np.array([18+math.cos(i*math.tau/17)*r*1.58,303+math.sin(i*math.tau/17)*r*1.48]) for i,r in enumerate([12,11,14,10,13,14,10,12,16,11,12,10,14,11,12,10,14])]
def side(a,b,p):
 return (b[0]-a[0])*(p[2]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def half(poly,a,b,keep):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  u=keep*side(a,b,p);v=keep*side(a,b,q)
  if u>=-1.e-7:out.append(p)
  if u*v<0:out.append(p+(q-p)*(u/(u-v)))
 return out
def outside(tri):
 fragments=[tri]
 for j,a in enumerate(border):
  b=border[(j+1)%len(border)];kept=[]
  for frag in fragments:
   p=frag
   for a0,b0 in [(center[[0,2]],a),(a,b),(b,center[[0,2]])]:
    if len(p)<3:break
    negative=half(p,a0,b0,-1)
    if len(negative)>=3:kept.append(negative)
    p=half(p,a0,b0,1)
  fragments=kept
 return fragments
def emit(m,pts,slot):
 if len(pts)<3:return
 for j in range(1,len(pts)-1):
  tri=[pts[0],pts[j],pts[j+1]]
  if np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))>.00005:m.poly([v*.01 for v in tri],slot,smooth=False)
def intersect(pts):
 xz=np.array(pts)[:,[0,2]]
 return np.all(xz.min(axis=0)<[45,331]) and np.all(xz.max(axis=0)>[-9,275])
def extract(obj,slot_names,whole,broken):
 v=[np.array(obj.matrix_world@p.co)*[100,-100,100] for p in obj.data.vertices];names=[s.name.split('.')[0] for s in obj.material_slots]
 obj.data.calc_loop_triangles()
 for f in obj.data.loop_triangles:
  name=names[f.material_index]
  if name not in slot_names:continue
  pts=[v[i] for i in reversed(f.vertices)]
  if whole:emit(whole,pts,name)
  for frag in (outside(pts) if intersect(pts) else [pts]):emit(broken,frag,name)
intact,broken=Mesh(),Mesh();extract(model,{'Windshield','GlassInner'},intact,broken);intact.save('SM_UnitTwo_IntactPane');broken.save('SM_UnitTwo_OpenPane')
scar=Mesh()
for i in range(4):
 bpy.ops.import_scene.fbx(filepath=str(D/('SM_UnitTwo_Fracture'+str(i)+'.fbx')))
 ob=bpy.context.selected_objects[0];extract(ob,{'Silver','Recess'},None,scar)
for j,a in enumerate(border):
 b=border[(j+1)%len(border)];p,q=[project(glass,*u) for u in (a,b)];r=p+np.array([0,2.2,0]);s=q+np.array([0,1.5,0])
 emit(scar,[p+[0,-.6,0],q+[0,-.6,0],s,r],'Silver')
 p1=project(glass,*(a+(a-center[[0,2]])*.08))
 emit(scar,[p+[0,-.55,0],q+[0,-.55,0],p1+[0,-.58,0]],'Silver')
scar.save('SM_UnitTwo_BrokenEdge')
chip=Mesh();p=np.array([[-.038,0,-.020],[.028,0,-.026],[.009,0,.047]]);chip.poly(p,'Silver');chip.poly((p+np.array([0,.004,0]))[::-1],'Recess');chip.save('SM_UnitTwo_LaminateChip')
print('PUNCTURE READY',len(broken.f),len(scar.f),flush=True)
