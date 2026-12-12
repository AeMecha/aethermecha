"""Make the braced civil-defense variant from the approved EX-47E, and dress the pump exchange."""
from pathlib import Path
import sys,math,random,bpy
from mathutils import Vector,Matrix
from math import sin,cos,pi
here=Path(__file__).resolve().parent
D=here.parent/'Source/Relief';D.mkdir(exist_ok=True)
scene=bpy.context.scene;scene.frame_set(795);dg=bpy.context.evaluated_depsgraph_get()
# Bake evaluated rigid modules and seated workwear in their real assembly coordinates.
# Both feet are on the deck at this point in the original sequence.
parts={'Hull':[],'Legs':[]}
for ob in list(scene.objects):
 if ob.type!='MESH' or ob.hide_render or ob.name.startswith(('Wake ','KilnGateSurvey','SurveyFix')):continue
 obj=ob.evaluated_get(dg);me=bpy.data.meshes.new_from_object(obj,depsgraph=dg)
 me.transform(obj.matrix_world);copy=bpy.data.objects.new('Mill '+ob.name,me);scene.collection.objects.link(copy);parts['Legs' if ob.name.startswith(('Thigh','ShinPort','ShinStarboard','Foot','Toe','Ram')) else 'Hull'].append(copy)
for group,objects in parts.items():
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objects:ob.select_set(True)
 bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join()
 bpy.ops.export_scene.fbx(filepath=str(D/('SM_Line_EX47'+group+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
base=here.parents[1]/'SpyderTunnel/Authoring/bore.py'
env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=D;Mesh=env['Mesh']
r=random.Random(789);m=Mesh()
def box(p,s,k):m.box(p,s,k)
def tube(a,b,rad,k,n=12):m.tube([a,b],rad,k,n)
def line(p,rad,k,n=10):m.tube(p,rad,k,n)
# Flooded rail exchange. The groceries and fabric distinguish the first gallery from the pump tunnels.
for i in range(-8,13):
 y=i*2.4
 for side in [-1,1]:
  box((side*10.73,y,3.2),(.42,2.39,6.4),'Concrete')
  for x in (7.4,9.45):box((side*x,y,-.04),(2.03,2.385,.23),'Paving')
  box((side*6.33,y,.03),(.17,2.37,.29),'Iron')
  for j in range(3):box((side*6.34,y-.8+.53*j,.19),(.18,.23,.023),'CautionYellow')
  for z,rad in ((2.8,.115),(3.12,.065),(5.40,.15)):
   x=side*10.18;tube((x,y-1.205,z),(x,y+1.205,z),rad,'Oxide')
   tube((x,y-.03,z),(x,y+.03,z),rad+.035,'Steel',16)
  if i%2==0:
   box((side*9.8,y,3.23),(.36,.35,6.45),'Iron');box((side*9.8,y,.26),(.65,.61,.5),'Concrete')
   tube((side*9.8,y,4.55),(side*7.72,y,6.36),.092,'Iron')
 box((0,y,6.65),(21.84,2.395,.28),'Concrete')
 if i%2==0:
  box((0,y,6.33),(20.3,.29,.32),'Iron')
  for j in range(-4,5):
   tube((j*2,y,6.15),(j*2+.9,y,6.61),.049,'Steel',8)
   tube((j*2+.9,y,6.61),(j*2+1.95,y,6.15),.049,'Steel',8)
 for x in [-4.3,-3.25,2.1,3.15]:box((x,y,.002),(.082,2.41,.072),'Steel')
box((0,5,-.25),(22,51,.34),'Ballast')
# Rooflines, practical lamps and pipes carry on behind the playable set.
for s in [-1,1]:
 for i in range(8):
  y=-18+6*i;x=s*8.2
  line([(x+.17*sin(t*pi),y+6*t,5.95-.47*sin(pi*t)) for t in [j/14 for j in range(15)]],.033,'Cable')
  box((s*9.96,y,4.18),(.71,.19,.15),'Iron');box((s*9.66,y,4.05),(.34,.41,.10),'Lamp' if i%3 else 'RedGlass')
for j in range(4):
 y=-10+4.1*j;x=-8.77
 box((x-.83,y,1.23),(.21,3.52,2.47),'Coal')
 for k in range(16):box((x-.69,y, .29+k*.13),(.075,3.36,.095),'Iron')
 box((x+.23,y,1.02),(1.44,3.22,.13),'Iron')
 for off in [-1.42,1.42]:
  tube((x+.78,y+off,.08),(x+.78,y+off,2.67),.037,'Steel')
 for k in range(9):
  a=y-1.79+k*.4
  m.poly([(x-1.09,a,2.97),(x+1.09,a,2.62),(x+1.09,a+.40,2.64),(x-1.09,a+.40,2.97)],'Fabric' if k%3 else 'Oxide')
  box((x+.99,a+.18,2.53),(.065,.387,.19),'Fabric' if k%3 else 'Oxide')
 for k in range(13):
  px=x+r.uniform(-.3,.64);py=y+r.uniform(-1.47,1.47)
  if k%3:box((px,py,1.15),(.23,.31,.13),r.choice(['Fabric','Oxide','CautionYellow']))
  else:tube((px,py,1.09),(px,py,1.36),.095,'Steel')
for j in range(32):
 x=r.choice([-1,1])*r.uniform(8.25,9.47);y=r.uniform(-16,24);z=.082
 for h in range(r.choice([1,1,2,3])):
  w=r.uniform(.48,.85);box((x,y,z+.22),(w,.64,.43),'Graphite')
  for off in [-.18,.18]:box((x+off,y,z+.233),(.032,.66,.444),'Iron')
  box((x,y-.329,z+.24),(.18,.012,.056),'CautionYellow');z+=.45
for x in [-5.75,4.5]:
 for y in [8.5,15.3]:
  box((x,y,.45),(1.82,.66,.88),'Concrete');box((x,y,.87),(1.88,.67,.10),'Iron')
  for j in range(5):box((x-.72+j*.34,y-.34,.66),(.17,.022,.12),'CautionYellow')
# Deep bulkhead with an opening and service luminaires.
for y in [-19,28]:
 for x in [-7.2,7.2]:box((x,y,3.22),(7.27,.63,6.48),'Concrete')
 box((0,y,5.94),(7.42,.68,1.1),'Iron')
 for x in [-3.70,3.70]:
  box((x,y,2.58),(.31,.86,5.15),'Iron');box((x,y-.445,2.48),(.044,.03,3.72),'Amber')
for x in [-8.5,8.7]:
 for a in range(6):
  y=14+a*1.22;tube((x,y,.06),(x,y,1.07),.046,'Steel')
 line([(x,14,1.07),(x,20.1,1.07)],.046,'Iron')
m.save('SM_Line_Exchange')
m=Mesh();m.poly([(-6.24,-19,.04),(6.24,-19,.04),(6.24,28,.04),(-6.24,28,.04)],'Flood');m.save('SM_Line_Spill')
# Interleaved shutter slats catch one moving highlight as the gate drops.
m=Mesh()
for j in range(41):
 z=.066+j*.125;box((0,0,z),(7.08,.105,.119),'Iron');box((0,-.064,z+.047),(7.10,.04,.025),'Steel')
for x in [-3.32,0,3.32]:box((x,0,2.55),(.073,.155,5.15),'Graphite')
box((0,0,0),(7.16,.23,.14),'CautionYellow');m.save('SM_Line_Shutter')
# External projector and rotary props, with common placement origins for their on-screen flashes.
for mode in ['Cutter','Rotary','Carbine']:
 m=Mesh();g=mode=='Carbine';l=.74 if g else 1.72;rad=.032 if g else .135
 box((0,l*.28,0),(rad*2.5,l*.52,rad*2.47),'Graphite')
 box((0,l*.30,.025),(rad*2.74,l*.32,rad*1.66),'Iron')
 if g:
  box((0,-.13,-.033),(.080,.28,.08),'Coal');box((0,.14,-.078),(.077,.085,.16),'Graphite')
  box((0,.21,.061),(.043,.23,.023),'Iron');box((0,.21,.088),(.036,.069,.035),'Coal')
 if mode=='Rotary':
  for j in range(6):
   x=.087*cos(j*pi/3);z=.087*sin(j*pi/3)
   tube((x,.49,z),(x,l,z),.036,'Steel',16)
  for k in [.55,1.31,1.55]:tube((0,k,0),(0,k+.067,0),.147,'Graphite',24)
 else:
  tube((0,.31*l,0),(0,.99*l,0),rad,'Iron',16)
  for k in [.48,.54,.60,.66,.72,.88]:tube((0,l*k,0),(0,l*(k+.035),0),rad*1.31,'Steel',16)
  if not g:tube((0,l-.021,0),(0,l,0),rad*.77,'Lamp',24)
 m.save('SM_Line_'+mode)
print('RELIEF FOUNDRY READY')
