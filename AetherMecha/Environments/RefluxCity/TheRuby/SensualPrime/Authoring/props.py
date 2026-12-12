"""One serviceable three-piece console, a handheld dynamic mic and the resident's own frames."""
import bpy,math,sys
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
src=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
mats={};objs=[]
def finish(o,n,m):
 o.name=n
 if m not in mats:mats[m]=bpy.data.materials.new(m)
 o.data.materials.append(mats[m]);objs.append(o);return o
def cube(n,xyz,dims,m,b=.003):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object
 for v in o.data.vertices:v.co=Vector([a*b for a,b in zip(v.co,dims)])
 if b:
  mod=o.modifiers.new('Fold radius','BEVEL');mod.width=b;mod.segments=2;bpy.ops.object.modifier_apply(modifier=mod.name)
 return finish(o,n,m)
def cyl(n,xyz,r,h,m,verts=36):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=xyz);o=finish(bpy.context.object,n,m)
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
def pipe(n,pts,r,m):
 curve=bpy.data.curves.new(n,'CURVE');curve.dimensions='3D';curve.resolution_u=6;curve.bevel_depth=r;curve.bevel_resolution=1
 spl=curve.splines.new('BEZIER');spl.bezier_points.add(len(pts)-1)
 for q,pt in zip(spl.bezier_points,pts):q.co=pt;q.handle_left_type=q.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,curve);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');return finish(o,n,m)
def label(txt,pos,size,mat,rotation=(0,0,0)):
 c=bpy.data.curves.new(txt,'FONT');c.body=txt;c.size=size;c.extrude=.00025;c.align_x='CENTER';o=bpy.data.objects.new(txt,c);bpy.context.collection.objects.link(o);o.location=pos;o.rotation_euler=rotation
 bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');finish(o,'Silk screen '+txt,mat)
def export(n,objects):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object
 bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o.name=n
 bpy.ops.export_scene.fbx(filepath=str(src/(n+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
 objs.clear()
cube('Folded load rail',(0,0,-.15),(2.03,.67,.10),'Powder',.009)
for s in (-1,1):
 for y in (-.25,.24):cube('Square tube leg',(s*.82,y,-.87),(.062,.055,1.40),'Powder',.006)
 pipe('Bracing',[(s*.85,-.21,-1.47),(s*.56,-.21,-1.20),(s*.28,-.21,-.94)],.019,'Hardware')
cube('Rack case',(0,-.06,-.59),(1.34,.42,.70),'Powder',.016)
for row in range(5):
 z=-.34-row*.114;cube('Rack face',(0,-.278,z),(1.24,.022,.10),'Rubber')
 for i in range(11):cube('Vent slit',(-.45+i*.060,-.292,z),(.036,.004,.010),'Inset',.001)
 cube('Carrier light',(.49,-.294,z),(.025,.005,.009),'Amber')
label('THE RUBY   /   HOUSE SOUND',(0,-.299,-.88),.036,'Legend',(pi/2,0,0))
for s in (-1,1):
 x=s*.618;cube('Digital platter deck',(x,0,-.061),(.645,.572,.097),'Powder',.012)
 cyl('Isolated platter',(x,.003,-.005),.186,.030,'Hardware',80);cyl('Ribbed rim',(x,.003,.012),.178,.015,'Rubber',80)
 cyl('Top platter',(x,.003,.021),.157,.005,'Powder',80);cyl('Center display',(x,.003,.026),.063,.005,'Readout',48)
 for j in range(24):
  t=2*pi*j/24; o=cube('Platter index',(x+.165*cos(t),.003+.165*sin(t),.021),(.006,.014,.002),'Legend',0);o.rotation_euler.z=t
 for j in range(4):
  for k in range(2):cube('Cue pad',(x-.191+j*.055,.181+k*.042,-.005),(.044,.029,.014),'Amber' if (j+k)%4==0 else 'Rubber')
 cube('LCD frame',(x,-.225,-.003),(.305,.069,.012),'Inset')
 for j in range(32):cube('Spectrum segment',(x-.138+j*.0087,-.225,.005),(.005,.011+.026*abs(sin(j*1.43)),.002),'Readout',0)
 for j in range(3):cyl('Transport',(x+.257,-.14+j*.10,.002),.016,.025,'Hardware')
 label('DECK  '+('A' if s<0 else 'B'),(x,-.277,-.009),.016,'Legend')
cube('Four-bus mixer',(0,0,-.06),(.535,.585,.10),'Powder',.01)
for j in range(4):
 x=(j-1.5)*.091
 for i in range(4):
  y=-.22+.075*i;cyl('EQ rotary',(x,y,.014),.017,.045,'Rubber',18);cube('Pointer',(x,y+.006,.038),(.003,.009,.0015),'Legend',0)
 cube('Fader channel',(x,.145,-.003),(.009,.154,.009),'Inset')
 cube('Fader grip',(x,.153+.039*sin(2*j),.014),(.040,.017,.027),'Hardware')
 for l in range(5):cube('Meter',(x+.031,.087+l*.012,.001),(.007,.007,.003),'Readout' if l<3 else 'Amber',0)
cube('Crossfader track',(0,.252,-.004),(.235,.012,.008),'Inset');cube('Crossfader handle',(-.027,.252,.013),(.023,.043,.029),'Rubber')
for j in range(6):
 x=(j-2.5)*.105;pipe('Signal lead',[(x,-.296,-.05),(x-.03,-.365,-.12),(x-.10,-.33,-.32),(x*.8,-.225,-.57)],.005,'Rubber')
export('SM_RubyBroadcastDeck',objs)
# The microphone's origin is the grip centre. Its grille points up local Z.
cyl('Handheld barrel',(0,0,-.022),.018,.132,'Rubber',40);cyl('Gain ring',(0,0,.041),.020,.013,'Bronze')
for z,r,h in [(.054,.022,.012),(.070,.028,.023),(.088,.030,.020),(.103,.026,.012),(.111,.019,.006)]:cyl('Microphone grille',(0,0,z),r,h,'Grille',40)
for j in range(7):
 z=.066+j*.0067;cyl('Steel windscreen rib',(0,0,z),.0286-.001*abs(j-3),.0015,'Hardware',40)
export('SM_HouseMicrophone',objs)
# Two faceted, opaque wrap lenses with a continuous brow; swept sides follow the temples.
for sign in (-1,1):
 outline=[(.005,.017),(.025,.022),(.064,.019),(.083,.010),(.077,-.011),(.056,-.022),(.025,-.020),(.009,-.011)]
 def vertex(x,z,dy=0):return (sign*x,-.014+.027*(x/.083)**2+dy,z)
 vertices=[vertex(x,z) for x,z in outline]+[vertex(.044,0,-.003)]
 faces=[(i,(i+1)%8,8) for i in range(8)]
 g=bpy.data.meshes.new('Laminated red glass');g.from_pydata(vertices,[],faces);g.update()
 o=bpy.data.objects.new('Smoked garnet visor',g);bpy.context.collection.objects.link(o);finish(o,o.name,'Optic')
 for f in g.polygons:f.use_smooth=True
 pipe('Black gasket',[vertex(x,z,.001) for x,z in outline+[outline[0]]],.0028,'Rubber')
 pipe('Brow rail',[vertex(x,z+.002,.001) for x,z in outline[:4]],.0026,'Hardware')
 pipe('Temple hinge',[vertex(.08,.009), (sign*.089,.036,.010),(sign*.087,.073,.006)],.004,'Rubber')
pipe('Bridge',[(-.011,-.012,.012),(0,-.017,.016),(.011,-.012,.012)],.0035,'Hardware')
pipe('Head strap',[(-.087,.064,.005),(-.093,.114,.005),(-.077,.175,.006),(0,.197,.005),(.077,.175,.006),(.093,.114,.005),(.087,.064,.005)],.006,'Rubber')
export('SM_BramFittedGoggles',objs)
