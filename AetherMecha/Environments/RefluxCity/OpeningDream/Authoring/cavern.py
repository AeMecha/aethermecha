"""Closed cavern and fluted mineral formations. Coordinates are in metres, in the level's axes."""
from pathlib import Path
import bpy, math, random
from math import sin,cos,pi
from mathutils import noise, Vector
D=Path(__file__).resolve().parents[1]
out=D/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(41073)
def field(x,y,z=0):return noise.noise_vector(Vector((x,y,z)))[0]
def ceiling(x,y):
 return 48 - 14*math.exp(-((x+53)/69)**2-((y-144)/65)**2) + 13*sin(.017*x+.008*y) + 10*cos(.012*x-.023*y) + 14*field(x*.019,y*.019,.32)+4*field(x*.065,y*.065,2.9)
class Surface:
 def __init__(self):self.p=[];self.f=[]
 def vertex(self,p):self.p.append(tuple(p));return len(self.p)-1
 def ring(self,points):return [self.vertex(p) for p in points]
 def link(self,first,second,flip=False):
  for i in range(len(first)):
   j=(i+1)%len(first);q=(first[i],first[j],second[j],second[i]);self.f.append(q[::-1] if flip else q)
 def close(self,loop,p,flip=False):
  k=self.vertex(p)
  for i,a in enumerate(loop):
   q=(a,loop[(i+1)%len(loop)],k);self.f.append(q[::-1] if flip else q)
 def save(self,name,material,smooth=True,uv_layers=()):
  mesh=bpy.data.meshes.new(name)
  mesh.from_pydata([(x,-y,z) for x,y,z in self.p],[],[f[::-1] for f in self.f]);mesh.update()
  mat=bpy.data.materials.get(material) or bpy.data.materials.new(material);mesh.materials.append(mat)
  for poly in mesh.polygons:poly.use_smooth=smooth
  for index,uvs in enumerate(uv_layers):
   uv=mesh.uv_layers.new(name='UV'+str(index));uv.data.foreach_set('uv',[n for face in uvs for pair in reversed(face) for n in pair])
  ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);bpy.ops.object.select_all(action='DESELECT')
  ob.select_set(True);bpy.context.view_layer.objects.active=ob
  bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
  bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
def outline(a):
 return 1+.055*sin(3*a+.46)+.035*sin(7*a-.26)+.025*cos(11*a)
def xy(a,r):
 k=outline(a)*r
 return 383*k*cos(a),49+414*k*sin(a)
s=Surface();times=[i*2*pi/224 for i in range(224)];last=None
for j in range(1,46):
 r=j/45;row=[]
 for a in times:
  x,y=xy(a,r);row.append((x,y,ceiling(x,y)-21*r**7))
 loop=s.ring(row)
 if last:s.link(last,loop)
 else:s.close(loop,(0,49,ceiling(0,49)),True)
 last=loop
for j in range(1,43):
 t=j/42;row=[]
 for a in times:
  ox,oy=xy(a,1);zroof=ceiling(ox,oy)-21
  z=zroof+(-170-zroof)*t
  radial=1+.055*sin(pi*t)-.17*t**3+.042*sin(pi*t)*field(ox*.018,oy*.018,z*.039)
  x,y=xy(a,radial);row.append((x,y,z+sin(pi*t)*4*field(x*.051,y*.051,z*.054)))
 loop=s.ring(row);s.link(last,loop);last=loop
for j in range(1,19):
 r=.83*(1-j/19);row=[]
 for a in times:
  x,y=xy(a,r);row.append((x,y,-170-11*(1-r/.83)+3*sin(j*pi/19)*field(x*.025,y*.025,.35)))
 loop=s.ring(row);s.link(last,loop);last=loop
s.close(last,(0,49,-181))
s.save('SM_EnclosingKarst','Bedrock')
# A mineral pendant broadens at its attachment, narrows through asymmetric shoulders,
# and splits into fine parallel flutes and side drips. The tips lean with the original fissure.
def pendant(s,x,y,z,length,radius,seed,branch=False):
 R=random.Random(seed);n=36 if not branch else 20;rows=35 if not branch else 17
 phase=R.uniform(0,2*pi);skew=R.uniform(.54,.87);bendx=R.uniform(-.25,.25)*radius;bendy=R.uniform(-.32,.32)*radius
 last=None
 fault=R.uniform(.23,.47);kink=R.uniform(.073,.19);ripple=R.uniform(10.5,15.4)
 for j in range(rows):
  t=j/rows;u=1-t
  rr=radius*(.62*u**1.5+.25*u**.67+.13*math.exp(-((t-.19)/.13)**2))
  cx=x+bendx*sin(t*pi*.8)+radius*.038*sin(t*7+phase)*t;cy=y+bendy*t
  # Water-fed growth leaves an offset lip above a narrow throat.
  bulge=1.+.24*math.exp(-((t-fault)/.115)**2)-.16*math.exp(-((t-fault-.13)/.074)**2)
  rr*=bulge*(1.+.085*sin(ripple*t+phase)+.044*sin(t*36.+phase*.63))
  cx+=radius*kink*math.tanh((t-fault)*6.);cy+=radius*.055*sin(9.*t+phase)
  row=[]
  for i in range(n):
   a=2*pi*i/n
   flutes=1+.20*cos(3*a+phase)+.095*sin(8*a+.8*t+phase)+.055*sin(12*a-t+phase)
   runnel=.076*field(2.9*cos(a)+phase,2.9*sin(a),t*3.5)
   r=rr*(flutes+runnel+.05*sin(4.6*t+5*a)+.028*cos(37.*t+2.*a));zz=z-length*t+.067*length*u*sin(pi*t)*sin(2*a+phase)
   row.append((cx+r*cos(a),cy+skew*r*sin(a),zz))
  loop=s.ring(row)
  if last:s.link(last,loop,True)
  else:s.close(loop,(x,y,z+.03*length))
  last=loop
 s.close(last,(x+bendx*sin(pi*.8),y+bendy,z-length),True)
def cluster(s,x,y,length,radius,count,seed):
 R=random.Random(seed)
 for k in range(count):
  a=R.uniform(0,2*pi);d=radius*(R.random()**.48)*1.72 if k else 0
  xx=x+d*cos(a);yy=y+d*sin(a)*.76
  factor=(.89+R.random()*.19) if not k else (.26+.64*R.random())*(1-.21*d/radius)
  z=ceiling(xx,yy)+6;pendant(s,xx,yy,z,length*factor,radius*(1. if not k else R.uniform(.11,.42)),seed*127+k)
features=[(34,86,83,13),(-55,104,86,17),(70,170,91,16),(-110,205,111,21),(4,257,84,20),(140,235,82,13),(98,-92,86,19),(-77,-112,99,16),(21,-143,94,23),(-144,-59,80,14),(-163,48,77,18),(158,38,70,11)]
s=Surface()
for i,(x,y,h,r) in enumerate(features):cluster(s,x,y,h,r,rng.randint(10,18),410+i)
s.save('SM_HangingCathedrals','Flowstone')
s=Surface()
for j in range(102):
 x=rng.uniform(-300,300);y=rng.uniform(-240,360)
 if x*x+y*y<45**2:continue
 if ((x/355)**2+((y-49)/360)**2)>.92:continue
 rr=rng.uniform(1.8,7.7);cluster(s,x,y,rng.uniform(14,50),rr,rng.randint(3,7),540+j)
s.save('SM_VaultFringe','Flowstone')
# Broad shell-to-floor buttresses take the place of the former straight-sided pillars.
s=Surface()
for index,(x,y,rad) in enumerate([(-111,139,13),(133,192,15),(-62,255,11),(55,319,16),(-177,57,13),(188,57,14),(-149,-117,15),(111,-158,19)]):
 last=None;top=ceiling(x,y)+8;ph=rng.random()*2*pi
 for j in range(35):
  t=j/34;z=-173+t*(top+173);cx=x+4*sin(t*pi*1.3+ph);cy=y+2.8*cos(t*4+ph)
  rr=rad*(.56+.75*(1-t)**5+1.22*t**7+.18*t+.056*sin(15*t+ph))
  row=[]
  for i in range(48):
   a=i*pi/24;w=rr*(1+.18*cos(5*a+ph)+.1*sin(9*a+t+ph)+.075*field(3*cos(a),3*sin(a),z*.047))
   row.append((cx+w*cos(a),cy+w*1.18*sin(a),z))
  loop=s.ring(row)
  if last:s.link(last,loop)
  last=loop
s.save('SM_StoneButtresses','Bedrock')
# Each mote carries a deterministic seed and physical radius in its second UV set.
def dust(name,samples):
 s=Surface();uv0=[];uv1=[]
 for x,y,z,r in samples:
  ids=s.ring([(x-r,y,z-r),(x+r,y,z-r),(x+r,y,z+r),(x-r,y,z+r)]);s.f.append(tuple(ids));uv0.append([(0,0),(1,0),(1,1),(0,1)])
  v=rng.uniform(.03,.98);uv1.append([(v,1-r*100)]*4)
 s.save(name,'SuspendedSilt',False,[uv0,uv1])
parts=[]
for i in range(1800):
 x=rng.uniform(-8,8);y=rng.uniform(-9,9);z=rng.uniform(-4,4)
 if abs(x)<.45 and -1.2<y<.85 and -.1<z<.65:continue
 parts.append((x,y,z,rng.uniform(.0014,.0068)))
for i in range(210):
 x=rng.uniform(-2.5,2.5);y=rng.uniform(-2.7,2.9);z=rng.uniform(-1.15,1.65)
 if abs(x)<.52 and -1.15<y<1.06 and -.16<z<.79:continue
 parts.append((x,y,z,rng.uniform(.0015,.0065)))
dust('SM_CloudMotes',parts)
parts=[]
for i in range(4600):
 x=rng.uniform(-120,127);y=rng.uniform(-100,174);z=rng.uniform(-68,21)
 parts.append((x,y,z,rng.uniform(.010,.054)))
dust('SM_CavernMotes',parts)

