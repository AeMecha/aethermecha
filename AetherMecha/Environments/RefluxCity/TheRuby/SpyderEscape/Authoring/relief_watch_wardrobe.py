"""Dress three male VRoid watchmen in their native rig's workwear and fitted municipal armor."""
import bpy,math,sys
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector
variant=sys.argv[-1];D=Path(__file__).resolve().parents[1]/'Source/Relief'
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');face=bpy.data.objects['Face']
helmet=True
keep=('jacket • open field shell','plain work shirt','gray knit undershirt','dark leather belt','oxidized rectangular buckle')
for o in list(bpy.context.scene.objects):
 if o.type=='MESH' and o.name not in ('Face','Body') and not any(s in o.name.lower() for s in keep):
  bpy.data.objects.remove(o,do_unlink=True)
# A different jaw and brow silhouette for each casting, propagated to every expression.
for key in face.data.shape_keys.key_blocks:
 for v in key.data:
  x,y,z=v.co
  if 1.475<z<1.65:
   jaw=math.exp(-((z-1.516)/.041)**2);brow=math.exp(-((z-1.632)/.014)**2)*math.exp(-((abs(x)-.038)/.026)**2)
   v.co.x=x*(1+({'Iron':.14,'Ash':.08,'Flint':.17}[variant])*jaw)
   v.co.y=y-(.004 if variant=='Ash' else .007)*brow
   v.co.z=z-.004*brow
materials={}
for slot in ['Ceramic','Gasket','Nickel','Rescue','Canvas','Rank','Visor','Signal']:
 materials[slot]=bpy.data.materials.new('W9_'+slot)
parts=[]
def piece(name,verts,faces,bone,slot,bev=0,smooth=False):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj);m.materials.append(materials[slot]);vg=obj.vertex_groups.new(name=bone);vg.add(list(range(len(verts))),1,'REPLACE')
 uv=m.uv_layers.new(name='Surface')
 for p in m.polygons:
  p.use_smooth=smooth
  for idx in p.loop_indices:
   xyz=m.vertices[m.loops[idx].vertex_index].co;uv.data[idx].uv=(xyz.x*3.1+xyz.y*.7,xyz.z*4.5+xyz.y*.5)
 parts.append(obj);return obj
def sheet(name,rows,bone,slot,smooth=True):
 n=len(rows[0]);verts=sum(rows,[]);faces=[]
 for j in range(len(rows)-1):
  for k in range(n):
   i=j*n+k;h=j*n+(k+1)%n;faces.append((i,i+n,h+n,h))
 return piece(name,verts,faces,bone,slot,smooth=smooth)
H='J_Bip_C_Head';C='J_Bip_C_UpperChest'
def cap(t,a,out):
 phi=.015+t*(1.96-.72*max(0,cos(a))**1.1-.015)
 return ((.124+out)*sin(phi)*sin(a),-.006-(.151+out)*sin(phi)*cos(a),1.627+(.149+out)*cos(phi))
if variant=='Ash':
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 from relief_keeper_hair import style
 style(materials,piece)
if helmet:
 for lo,hi,thick,n,mat in [(0,1,.001,20,'Ceramic'),(.88,.965,.0035,4,'Gasket'),(.967,1.004,.0036,3,'Nickel')]:
  sheet('Stamped shell',[[cap(lo+(hi-lo)*j/n,2*pi*k/80,thick) for k in range(80)] for j in range(n+1)],H,mat)
 # A projecting rolled brim and an underside give the front an unbroken silhouette in close-up.
 for sidewall,mat in [(0,'Ceramic'),(1,'Gasket'),(2,'Nickel')]:
  rows=[]
  for k in range(4):
   row=[]
   for j in range(81):
    a=-1.39+2.78*j/80;blend=sin(j*pi/80)**.72
    x,y,z=cap(.948,a,.003)
    if sidewall==0:b=k/3;z-=.007*b
    elif sidewall==1:b=1-k/3;z-=.005+.007*b
    else:b=1;z-=.007+.005*(k/3)
    row.append((x+.005*b*blend*sin(a), y-.035*blend*b,z-.003*blend*b))
   rows.append(row)
  pts=sum(rows,[]);polys=[(k*81+j,k*81+j+1,(k+1)*81+j+1,(k+1)*81+j) for k in range(3) for j in range(80)]
  if sidewall in (0,2):polys=[tuple(reversed(f)) for f in polys]
  piece('Formed rescue brim',pts,polys,H,mat,smooth=True)
 # External reinforcing ribs are pressed into the crown.
 for a in (-.53,.53):
  rows=[[cap(.18+j*.62/21,a+offset,out) for offset,out in [(-.050,.002),(-.026,.006),(.026,.006),(.05,.002)]] for j in range(22)]
  piece('Crown ribs',sum(rows,[]),[(k*4+j,(k+1)*4+j,(k+1)*4+j+1,k*4+j+1) for k in range(21) for j in range(3)],H,'Ceramic',smooth=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relief_service_armor import dress
dress(piece,materials)
from relief_armor_finish import fit
fit(piece)
from relief_armor_front import dress_front
dress_front(piece)
body=bpy.data.objects['Body'];glove=len(body.data.materials);body.data.materials.append(materials['Gasket'])
for poly in body.data.polygons:
 mid=body.matrix_world@poly.center
 if (abs(mid.x)>.13 and 1.26<mid.z<1.47) or (1.1<mid.z<1.425 and abs(mid.x)<.16):poly.material_index=glove
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 uv=o.data.uv_layers
 if uv.active:
  chosen=uv.active.name
  for l in list(uv):
   if l.name!=chosen:uv.remove(l)
  uv.active.name='Surface'
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
 if o.type=='MESH':o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=face;bpy.ops.object.join()
# The face has the original armature modifier and the complete VRoid expression set.
arm.select_set(True);face.select_set(True);arm.hide_set(False)
bpy.ops.export_scene.fbx(filepath=str(D/('SK_Watch_'+variant+'.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')
print('WATCH MESH',variant,len(face.data.vertices))
