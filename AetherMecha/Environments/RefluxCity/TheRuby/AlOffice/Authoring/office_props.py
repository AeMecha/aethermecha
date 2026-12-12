"""Build the office furnishings in centimetres, in Al's seated frame."""
from pathlib import Path
import math, random, bpy
from mathutils import Vector
from math import sin,cos,pi
S=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
items=[];materials={};rng=random.Random(390)
def pt(x):return Vector((x[0]*.01,-x[1]*.01,x[2]*.01))
def mat(o,n,m):
 o.name=n
 if m not in materials:materials[m]=bpy.data.materials.new(m)
 o.data.materials.append(materials[m]);items.append(o);return o
def cube(n,p,dim,m,bevel=.25,angle=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pt(p));o=bpy.context.object
 for v in o.data.vertices:v.co=Vector([v.co[i]*dim[i]*.01 for i in range(3)])
 if bevel:
  mod=o.modifiers.new('Worn edges','BEVEL');mod.width=bevel*.01;mod.segments=3;bpy.ops.object.modifier_apply(modifier=mod.name)
 o.rotation_euler.z=-angle;return mat(o,n,m)
def cone(n,p,r1,r2,h,m):
 bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r1*.01,radius2=r2*.01,depth=h*.01,location=pt(p))
 o=mat(bpy.context.object,n,m)
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
def wire(n,points,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=5;c.bevel_depth=.01*r;c.bevel_resolution=2
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for b,p in zip(sp.bezier_points,points):b.co=pt(p);b.handle_left_type=b.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return mat(o,n,m)
def panel(n,points,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata([pt(p) for p in points],[],[(0,3,2,1)]);mesh.update()
 uv=mesh.uv_layers.new(name='UVMap')
 for l in mesh.loops:uv.data[l.index].uv=[(0,1),(1,1),(1,0),(0,0)][l.vertex_index]
 o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);return mat(o,n,m)
def export(n):
 bpy.ops.object.select_all(action='DESELECT')
 for o in items:o.select_set(True)
 bpy.context.view_layer.objects.active=items[0];bpy.ops.object.join();o=bpy.context.object;bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o.name=n
 bpy.ops.export_scene.fbx(filepath=str(S/(n+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE');items.clear()
def rod(n,p,q,r,m):return wire(n,[p,q],r,m)
# Chair support separates the padded surfaces from the steel undercarriage.
cone('Gas lift',(0,0,26),3.35,3.35,29,'BlackSteel')
for i in range(5):
 a=i*2*pi/5;loc=(27*cos(a),27*sin(a));rod('Spider leg',(0,0,17),(*loc,7),2.25,'Iron');cube('Caster',(*loc,4.6),(8.1,5.4,8.8),'Rubber',2.,a)
cube('Seat pan',(0,2,43),(57,51,9),'BlackSteel',3.);cube('Seat cushion',(0,3,46),(57,51,9),'Pad',3.1)
for s in (-1,1):
 rod('Back loop',(s*23,-16,39),(s*24,-20,85),1.55,'Iron')
 rod('Armrest post',(s*27,-6,43),(s*29,-3,69),1.3,'Iron');cube('Elbow rest',(s*29,0,70),(7.5,31,4),'Rubber',1.8)
o=cube('Padded back',(0,-22,79),(60,10,61),'Pad',4);o.rotation_euler.x=-.11
for z in (58,76,94):cube('Stitched channel',(0,-16.1-(z-79)*.11,z),(50,1.,.65),'Binding',.25)
export('SM_Al_Chair')
# Reused equipment rack converted to a return desk.
cube('Workbench return',(89,19,73),(97,175,4.5),'Wood',1.);cube('Main leaf',(-6,81,73),(96,55,4.5),'Wood',1.)
for x,y in [(-47,99),(-47,60),(129,99),(45,-61),(130,-61),(45,60)]:
 cube('Angle iron leg',(x,y,36),(4,4,71),'Iron',.4)
for x in (42,136):cube('Lipped edge',(x,19,70.5),(2.5,175,3.1),'BlackSteel',.4)
cube('Drawer carcass',(108,64,36),(53,67,65),'Enamel',1.5)
for i in range(3):
 z=17+i*18;cube('Parts drawer',(80.9,64,z),(2.5,60,16),'Grey',.5);cube('Index card',(79.55,75,z),(1.,13,4.8),'Paper',.12)
 wire('Folded drawer pull',[(79,44,z),(76.5,45,z),(76.5,56,z),(79,57,z)],.65,'Iron')
export('SM_Al_Workdesk')
for typ,cx,cy,cz,ang in [('Bus',88,-28,112,-.15),('Plant',105,25,113,.20)]:
 # Left-to-right screen axis runs toward the open door. Face normal points into Al's chair.
 side=Vector((sin(ang),cos(ang),0));norm=Vector((-cos(ang),sin(ang),0));mid=Vector((cx,cy,cz))
 def point(s,d,z):return tuple(mid+s*side+d*norm+Vector((0,0,z)))
 # Cuboid thin in X, long in Y; sign compensates room convention.
 cube('Stamped monitor frame',tuple(mid),(5,51.5,29),'BlackSteel',1.2,-ang)
 panel('Phosphor glass',[point(-23.9,2.65,12),point(23.9,2.65,12),point(23.9,2.65,-12),point(-23.9,2.65,-12)],typ)
 for i in range(4):cube('Control',point(-20+i*2,2.72,-13.15),(.48,.94,.44),'Rubber',.10,-ang)
 cube('Pilot LED',point(21,2.75,-13),(.5,1.5,.48),'Green',.08,-ang)
 rod('Pivot arm',point(0,-1,-6),(cx+2,cy,79),1.75,'Iron');cube('Foot',(cx,cy,76.4),(18,26,2),'BlackSteel',.75,-ang)
 wire('Monitor loom',[point(7,-3,-8),(cx+8,cy+5,86),(cx+12,cy,78),(125,cy+13,76),(136,cy+9,64)],.65,'Rubber')
export('SM_Al_Monitors')
# Soft tapered paper cup; origin is the centre of its grip.
cone('Bleached paper',(0,0,0),3.00,4.07,10.4,'CupWhite')
for z,r,h,m in [(-5.05,3.1,.45,'CupWhite'),(4.99,4.22,.65,'CupWhite'),(5.52,4.28,.66,'Lid'),(6.05,3.88,.58,'Lid'),(6.5,3.53,.38,'Lid')]:
 cone('Rolled rim and sip lid',(0,0,z),r,r,h,m)
cube('Sip opening',(0,2.83,6.72),(1.58,.52,.08),'Rubber',.16)
export('SM_Al_LiddedCup')
# Half-unfolded wax-paper carton with individual browned tofu cubes and used chopsticks.
x,y,z=-29,73,75.3
cube('Tofu tray base',(x,y,z+.78),(15,11,1.5),'Kraft',.5)
for a,b in [(0,-1),(0,1),(-1,0),(1,0)]:
 C=Vector((x+a*7.6,y+b*5.5,z+3.8));dim=(15.9,.44,6.8) if b else (.44,11.7,6.8)
 cube('Folded carton side',tuple(C),dim,'Kraft',.18)
for j in range(9):
 a=x-4.8+(j%3)*4.5+rng.uniform(-.8,.8);b=y-2.8+(j//3)*2.6+rng.uniform(-.5,.5)
 cube('Seared tofu',(a,b,z+4+rng.uniform(-.4,1.4)),(4.1,3.5,3.9),'Tofu' if j%4 else 'Crust',.53,rng.uniform(-.45,.45))
panel('Printed face',[(x+7.3,y+5.76,z+7),(x-7.3,y+5.76,z+7),(x-7.3,y+5.76,z+.6),(x+7.3,y+5.76,z+.6)],'TofuLabel')
panel('Lid folded open',[(x-7.8,y-13,z+12),(x+7.8,y-13,z+12),(x+7.8,y-5.6,z+7),(x-7.8,y-5.6,z+7)],'Kraft')
for j in range(2):rod('Bamboo chopstick',(x-6+j*1.7,y+4,z+6.7),(x+3+j*2.5,y-16,z+12.8),.16,'Wood')
export('SM_Al_Tofu')
# Work in progress: a split meter casing, test leads, actual keycaps, notes and bench tools.
cube('Keyboard tray',(68,11,76.35),(22,49,1.8),'BlackSteel',.7)
for r in range(5):
 for j in range(14):
  if r==4 and 3<=j<=8 and j!=3:continue
  cube('Keycap',(60+r*3.5,-10+j*3.1+(7.8 if r==4 and j==3 else 0),77.65),(2.85,17.6 if r==4 and j==3 else 2.7,1.0),'Key',.25)
for i,(nx,ny,angle) in enumerate([(-4,80,.12),(14,89,-.19),(48,66,.07),(73,-36,.36)]):
 ex=(cos(angle),sin(angle));ey=(-sin(angle),cos(angle));w,h=(18,12)
 for j in range(3):cube('Folded slips',(nx+.28*j,ny,75.35+.11*j),(w,h,.1),'Paper',.03,angle+.018*j)
 def edge(a,b):return(nx+a*w/2*ex[0]+b*h/2*ey[0],ny+a*w/2*ex[1]+b*h/2*ey[1],75.72)
 panel('Job ticket',[edge(1,-1),edge(-1,-1),edge(-1,1),edge(1,1)],'Workslip')
for k,(x,y) in enumerate([(22,64),(59,49),(107,-49)]):
 rod('Nut driver shank',(x-4,y+1,76),(x+6,y-3,76),.49,'Steel')
 rod('Scuffed driver grip',(x+6,y-3,76.6),(x+13,y-5.8,76.6),1.18,'Ochre' if k==0 else 'Rubber')
for k in range(2):
 x=96+k*12;y=61+k*10
 wire('Looped patch lead',[(x+(9+j*.05)*cos(j*.35),y+(6+j*.05)*sin(j*.35),75.9+.025*j) for j in range(49)],.33,'Wire' if k==0 else 'Rubber')
 cube('Patch plug',(x-4,y-7,76.1),(2,3.6,1.6),'BlackSteel',.2)
cube('Open multimeter',(56,87,77),(9.5,18,3.3),'Ochre',.75,.24);cube('Meter inset',(56.7,84,78.8),(6.4,5.9,.3),'BlackSteel',.25,.24)
for k in range(9):cone('Washers and screws',(rng.uniform(6,26),rng.uniform(76,83),75.5),.64,.56,.4,'Steel')
# Adjustable bench lamp with two tension links and a warm enamel shade.
cone('Weighted base',(55,-23,76.1),7.4,6.8,1.6,'BlackSteel')
for dx in (0,2.1):rod('Lamp lever',(55+dx,-23,77),(64+dx,-27,99),.58,'Iron');rod('Lamp lever',(64+dx,-27,99),(50+dx,-19,113),.58,'Iron')
cone('Lamp shade',(50,-19,108),8.2,3.1,9.5,'Enamel');cone('Opal diffuser',(50,-19,103.2),7.5,7.4,.5,'Lamp')
export('SM_Al_Deskwork')
for j,(x,y,z,w,h,d) in enumerate([(-99,-61,0,48,40,30),(-95,-61,30,41,37,27),(-102,-58,57,37,32,22),(109,-87,0,51,44,34),(106,-86,34,45,40,30),(101,-86,64,42,37,28),(65,-82,0,35,36,27),(-69,-78,0,33,29,21)]):
 cube('Returnable spares carton',(x,y,z+d/2),(w,h,d),'Kraft' if j%3 else 'Grey',.72)
 cube('Waxed tape',(x,y,z+d+.035),(6.4,h+.13,.13),'Tape',.05)
 for sx in (-1,1):cube('Corner staple',(x+sx*(w*.5-2),y+h*.5+.05,z+d-3),(.36,.12,3),'Steel',.04)
 panel('Stores label',[(x+w*.39,y+h/2+.13,z+d*.83),(x-w*.29,y+h/2+.13,z+d*.83),(x-w*.29,y+h/2+.13,z+d*.32),(x+w*.39,y+h/2+.13,z+d*.32)],'Parcel')
export('SM_Al_Spares')

exec(compile((Path(__file__).parent/'bench_clutter.py').read_text(),'bench_clutter.py','exec'))
