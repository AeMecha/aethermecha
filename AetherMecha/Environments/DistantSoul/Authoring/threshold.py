"""Segmented cast-metal relay from the tunnel, repeated at the forest waterline."""
import bpy,math
from math import sin,cos,pi
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
v=[];faces=[];groups=[]
materials=['Iron','Brass','Oxide','Amethyst','Amber']
def arc(begin,end,radius,cross,depth,offset,material,sides=8,subdiv=48):
 start=len(v);n=max(2,round(subdiv*(end-begin)/360))
 for j in range(n+1):
  angle=math.radians(begin+(end-begin)*j/n)
  for k in range(sides):
   s=2*pi*k/sides+pi/8;rr=radius+cos(s)*cross
   v.append((rr*cos(angle),offset+depth*sin(s),1.19+rr*sin(angle)))
 for j in range(n):
  for k in range(sides):
   a=start+j*sides+k;b=start+j*sides+(k+1)%sides
   faces.append((a,b,b+sides,a+sides));groups.append(material)
 faces.extend([tuple(start+k for k in reversed(range(sides))),tuple(start+n*sides+k for k in range(sides))]);groups.extend([material,material])
for j in range(12):
 a=30*j+1.8;b=a+26.4
 arc(a,b,1.79,.105,.12,0,'Iron',8,148);arc(a+1,b-.6,1.69,.034,.034,.039,'Brass',8,155)
 arc(a+2,b-4,1.635,.013,.012,.035,'Amethyst',8,175)
 arc(a+4,b-.9,1.87,.026,.017,-.052,'Oxide',6,155)
 arc(a+7,a+11,1.85,.07,.15,.018,'Iron',8,165)
 for k in (5.5,16.5,21.5):
  arc(a+k,a+k+1.5,1.777,.065,.013,-.119,'Amber' if j%3==1 and k==16.5 else 'Brass',6,270)
for a,b in [(15,75),(129,169),(207,239),(283,334)]:
 arc(a,b,1.972,.023,.024,.02,'Brass',8,160)
 arc(a+1,b-4,1.946,.010,.010,.021,'Amber',6,160)
m=bpy.data.meshes.new('Interrupted windings');m.from_pydata(v,[],faces);m.update();o=bpy.data.objects.new('SM_DS_Threshold',m);bpy.context.collection.objects.link(o)
for name in materials:m.materials.append(bpy.data.materials.new(name))
for face,mat in zip(m.polygons,groups):face.material_index=materials.index(mat);face.use_smooth=True
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(Path(__file__).resolve().parents[1]/'Source/SM_DS_Threshold.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
