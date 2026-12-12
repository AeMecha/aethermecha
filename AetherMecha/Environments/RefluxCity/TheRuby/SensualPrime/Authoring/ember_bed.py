"""Irregular charred wood and glowing fissures at the source of the forest fire."""
import bpy,random,math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);rng=random.Random(317);S=Path(__file__).resolve().parents[1]/'Source'
mat=[bpy.data.materials.new(n) for n in ('Charcoal','Ember')];vs=[];faces=[];mids=[]
def branch(a,b,r0,r1,m,segments=9,rings=6):
 a,b=Vector(a),Vector(b);v=(b-a).normalized();x=v.cross(Vector((0,0,1)))
 if x.length<.02:x=v.cross(Vector((0,1,0)))
 x.normalize();y=v.cross(x);start=len(vs);jitter=[rng.uniform(.79,1.08) for _ in range(segments)]
 for k in range(rings):
  t=k/(rings-1);c=a.lerp(b,t);c.z+=.018*math.sin(math.pi*t)
  for j in range(segments):
   u=2*math.pi*j/segments;radius=(r0*(1-t)+r1*t)*jitter[j]*rng.uniform(.93,1.03)
   vs.append(c+(x*math.cos(u)+y*math.sin(u))*radius)
 for k in range(rings-1):
  for j in range(segments):
   i=start+k*segments;z=(j+1)%segments;faces.append((i+j,i+z,i+z+segments,i+j+segments));mids.append(m)
 for k in (0,rings-1):faces.append(tuple(start+k*segments+j for j in range(segments)));mids.append(m)
for j in range(14):
 angle=j*2.399+.22*rng.random();x,y=math.cos(angle),math.sin(angle)
 a=Vector((.72*x,.48*y,.06+rng.uniform(0,.03)));b=Vector((-.48*x+rng.uniform(-.13,.13),-.27*y,.10+rng.uniform(.02,.24)))
 r=rng.uniform(.04,.09);branch(a,b,r,.61*r,0,11)
 for k in range(3):
  t=rng.uniform(.17,.68);u=a.lerp(b,t);w=a.lerp(b,t+rng.uniform(.08,.26));u.z+=r*.72;w.z+=r*.72
  branch(u,w,.004,.0015,1,4,3)
for j in range(95):
 x,y=rng.uniform(-.68,.68),rng.uniform(-.43,.43)
 if x*x/.49+y*y/.20>1:continue
 branch((x,y,.012),(x+.018,y+.012,rng.uniform(.023,.085)),rng.uniform(.013,.046),.007,1 if j%4==0 else 0,6,3)
g=bpy.data.meshes.new('Charred wood');g.from_pydata(vs,[],faces);g.update()
for m in mat:g.materials.append(m)
for p,i in zip(g.polygons,mids):p.material_index=i
o=bpy.data.objects.new('SM_ClearingEmbers',g);bpy.context.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(S/'SM_ClearingEmbers.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
