"""A ribbed two-valve cockle and its resident chromatophore, with root-anchored feelers."""
import bpy,sys,math,random
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from geography import ROOT
bpy.ops.wm.read_factory_settings(use_empty=True)
meshverts=[];polys=[];slots=[];flow=[]
def vert(p,t=0,k=0):
 meshverts.append((p[0]/100,-p[1]/100,p[2]/100));flow.append((t,k));return len(meshverts)-1
def face(q,m):polys.append(tuple(reversed(q)));slots.append(m)
def shell():
 for upper in (0,1):
  for lining in (0,1):
   old=[]
   for l in range(34):
    r=.008+.992*l/33;row=[]
    for j in range(113):
     a=-1.30+2.60*j/112;rib=(.5+.5*cos(49*a+.12*r))**3
     x=6.*r*sin(a)*(1+.026*rib);y=8.4*r*cos(a)-3.4;belly=1.85*sin(pi*r*.98)*(.96-.35*abs(sin(a)))+.21*rib*r
     z=1.80+(.08 if lining else .0)+(-belly if upper==0 else .76*belly)
     if upper:z+=r*(4.9-.65*abs(sin(a)))*cos(a)
     if lining:z+=(.18 if not upper else -.18)
     row.append(vert((x,y,z)))
    if old:
     for j in range(112):
      q=(old[j],row[j],row[j+1],old[j+1]);face(q[::-1] if bool(upper)==bool(lining) else q,0 if not lining else 1)
    old=row
def ellipsoid(pos,rad,m):
 old=[]
 for h in range(19):
  lat=pi*(h+.001)/18;row=[]
  for j in range(32):
   a=2*pi*j/32;p=Vector((rad[0]*sin(lat)*cos(a),rad[1]*sin(lat)*sin(a),rad[2]*cos(lat)))
   row.append(vert(Vector(pos)+p))
  if old:
   for j in range(32):k=(j+1)%32;face((old[j],row[j],row[k],old[k]),m)
  old=row
shell();ellipsoid((0,1,2.12),(2.24,2.15,1.18),2)
# Three overlapping carapace plates float above the molten core. Gaps show orange channels.
for band,(ya,yb) in enumerate([(-.87,-.31),(-.246,.31),(.38,.79)]):
 prev=[]
 for j in range(11):
  v=ya+(yb-ya)*j/10.;rad=math.sqrt(1-v*v);ring=[]
  for k in range(33):
   ang=-1.17+2.34*k/32.;rib=.10+.05*cos((k-16)*pi/16)
   ring.append(vert(((2.24+rib)*rad*sin(ang),1+2.15*v,2.12+(1.18+rib)*rad*cos(ang))))
  if prev:
   for k in range(32):face((prev[k],prev[k+1],ring[k+1],ring[k]),5)
  prev=ring
for sign in (-1,1):
 for index,yy in enumerate((-.14,.92,1.98)):
  ellipsoid((sign*(1.59 if index!=1 else 1.95),yy,2.74),(.20,.23,.155),5)
 ellipsoid((sign*.80,2.78,2.83),(.28,.25,.22),5)
 ellipsoid((sign*.80,2.95,2.89),(.12,.16,.105),4)
for i in range(8):
 a=-1.35+2.7*i/7;le=5.5+1.3*sin(i*2.45);phase=(i+.5)/8
 def line(t):
  return Vector((1.4*sin(a)+(le*t+.68*t*t)*sin(a+.21*sin(t*5+i)),1.7+(le+.85)*t*cos(a)+.6*sin(i+4*t)*t,2.7+1.15*sin(t*4.5-.4+i*.24)*t+.72*sin(pi*t)-.6*t))
 prev=[]
 for h in range(46):
  t=h/45;pt=line(t);tangent=(line(t+.001)-line(t-.001)).normalized();b=tangent.cross(Vector((0,0,1))).normalized();c=tangent.cross(b)
  radius=(.29+.045*sin(t*16+i))*(1-t)**.68+.018
  ring=[vert(pt+radius*(b*cos(k*pi/5)+c*sin(k*pi/5)),t,phase) for k in range(10)]
  if prev:
   for j in range(10):k=(j+1)%10;face((prev[j],prev[k],ring[k],ring[j]),3)
  prev=ring
for x in [-.55,.55]:ellipsoid((x,2.98,2.56),(.18,.16,.15),4)
m=bpy.data.meshes.new('Living cockle');m.from_pydata(meshverts,[],polys);m.update()
ob=bpy.data.objects.new('SM_EmberCockle',m);bpy.context.collection.objects.link(ob)
for n in ['Periostracum','Nacre','Orange body','Liquid metal','Luminous organs','Smoked titanium enamel']:m.materials.append(bpy.data.materials.new(n))
uv=m.uv_layers.new(name='Flow')
for p,k in zip(m.polygons,slots):
 p.material_index=k;p.use_smooth=True
 for l in p.loop_indices:
  t,id=flow[m.loops[l].vertex_index];uv.data[l].uv=(t,1-id)
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source/SM_EmberCockle.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
