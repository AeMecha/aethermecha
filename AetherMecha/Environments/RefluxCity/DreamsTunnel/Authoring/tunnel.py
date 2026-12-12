"""Construct the Reflux lower line in metres, partitioned into five-metre service bays."""
import bpy,math,random,json
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector as V
s=Path(__file__).resolve().parents[1]/'Source'; out=s/'Meshes'
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(81374)
lights=[]; plates=[]; fans=[]
class Batch:
 def __init__(self): self.v=[];self.faces=[];self.uv=[];self.mi=[];self.materials=[]
 def face(self,pts,mat,uv=None):
  pts=[V(p) for p in pts]
  if uv is None:
   n=(pts[1]-pts[0]).cross(pts[2]-pts[0]); axis=max(range(3),key=lambda j:abs(n[j]))
   a,b=((1,2),(0,2),(0,1))[axis]
   uv=[(p[a]/2,p[b]/2) for p in pts]
  i=len(self.v)
  self.v.extend([(p.x,-p.y,p.z) for p in reversed(pts)])
  self.faces.append(tuple(range(i,i+len(pts))))
  self.uv.extend(reversed(uv))
  if mat not in self.materials:self.materials.append(mat)
  self.mi.append(self.materials.index(mat))
 def save(self,name):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.faces);mesh.update()
  for m in self.materials:mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
  mesh.polygons.foreach_set('material_index',self.mi)
  uv=mesh.uv_layers.new();uv.data.foreach_set('uv',[n for p in self.uv for n in p])
  obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
  bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
  bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
def box(c,dim,m,angle=0):
 x,y,z=c;a,b,h=[v/2 for v in dim]
 pts=[(x+i*a*cos(angle)-j*b*sin(angle),y+i*a*sin(angle)+j*b*cos(angle),z+k*h) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for ids in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]: g.face([pts[i] for i in ids],m)
def tube(a,b,r,m,n=9,r2=None):
 a,b=V(a),V(b);d=(b-a).normalized()
 if d.length<.1:return
 cross=d.cross(V((0,0,1)) if abs(d.z)<.92 else V((0,1,0))).normalized();cross2=d.cross(cross)
 l=[cross*cos(2*pi*i/n)+cross2*sin(2*pi*i/n) for i in range(n)]
 lo=[a+r*k for k in l];hi=[b+(r if r2 is None else r2)*k for k in l]
 for i in range(n):
  j=(i+1)%n;g.face([lo[i],lo[j],hi[j],hi[i]],m)
 g.face(lo[::-1],m);g.face(hi,m)
def cable(points,r,m,n=6):
 for a,b in zip(points,points[1:]): tube(a,b,r,m,n)
def arch(y,depth,r0,r1,m,start=0,stop=pi,steps=24):
 def p(t,r,dy):return (r*cos(t),y+dy,2.65+r*.84*sin(t))
 for i in range(steps):
  a=start+(stop-start)*i/steps;b=start+(stop-start)*(i+1)/steps
  pts=[p(a,r0,0),p(b,r0,0),p(b,r0,depth),p(a,r0,depth),p(a,r1,0),p(b,r1,0),p(b,r1,depth),p(a,r1,depth)]
  for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,4,7,3),(1,2,6,5)):g.face([pts[k] for k in face],m)
def plate(center,right,w,h,idx):
 right=V(right).normalized(); cen=V(center); up=V((0,0,1)); normal=right.cross(up)
 pts=[cen+right*w*a+up*h*b for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
 u0=(idx%4+.003)/4;u1=(idx%4+.997)/4;v1=1-(idx//4+.003)/4;v0=1-(idx//4+.997)/4
 g.face(pts,'Wayfinding',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
 for i in range(4):tube(pts[i],pts[(i+1)%4],.035,'Iron',6)
 plates.append([idx,list(center),list(normal)])
def fixture(p,hue,power,rad,style='point',target=None):
 lights.append([list(p),hue,power,rad,style,list(target or p)])
def wet(x,y,rx,ry):
 pts=[]; n=64; a=rng.random()*6;b=rng.random()*6
 for i in range(n):
  t=i*2*pi/n; r=1+.16*sin(3*t+a)+.09*cos(5*t+b)+.052*sin(9*t+a*.8)+.024*cos(16*t+b)
  pts.append((x+rx*r*cos(t),y+ry*r*sin(t),.013))
 for i in range(n):g.face([(x,y,.013),pts[i],pts[(i+1)%n]],'Water')
def rubble(x,y,r):
 n=rng.randint(5,8);a=rng.random()*6;low=[];high=[]
 for j in range(n):
  th=a+j*2*pi/n;rr=r*rng.uniform(.65,1.16)
  low.append((x+rr*cos(th),y+.68*rr*sin(th),.006))
  high.append((x+rr*.76*cos(th)+.08*r,y+.58*rr*sin(th),r*rng.uniform(.3,.78)))
 for j in range(n):g.face([low[j],low[(j+1)%n],high[(j+1)%n],high[j]],'Spall')
 peak=(x-.12*r,y+.08*r,.68*r)
 for j in range(n):g.face([high[j],high[(j+1)%n],peak],'Spall')
def rotor():
 global g
 g=Batch()
 tube((-.16,0,0),(.14,0,0),.254,'Iron',32)
 # The rotor lies in Y/Z. Its curved paddles disappear behind a stationary safety grille.
 for j in range(8):
  a=2*pi*j/8
  coords=[(.18,0),(.46,.02),(.87,.22),(.84,.52),(.59,.51),(.23,.22)]
  p=[(.035+.08*r,r*cos(a+b),r*sin(a+b)) for r,b in coords]
  for k in range(1,len(p)-1):g.face([p[0],p[k],p[k+1]],'Enamel')
 g.save('SM_DT_Impeller')
rotor()
span=5.2
for bay in range(-5,19):
 g=Batch();y=bay*span; mid=y+span*.5
 zone=0 if mid<30 else 1 if mid<56 else 2
 # Longitudinal construction joints and a water trough integrated in the paving.
 for k in range(4):
  for q,(x,w) in enumerate([(-4.42,1.72),(-2.40,2.26),(0,2.46),(2.40,2.26),(4.42,1.72)]):
   box((x,y+(k+.5)*span/4,-.122),(w-.015,span/4-.014,.243),'Paving' if (k+q+bay)%5 else 'Concrete')
 for side in (-1,1):
  box((side*5.34,mid,1.33),(.26,span,2.70),'Concrete')
  box((side*5.14,mid,.15),(.27,span-.015,.30),'Oxide')
  # Low wall tile dado / contrasting ceramic repair strips.
  for j in range(10):
   if zone==2 and (j+bay)%4==0:continue
   box((side*5.174,y+(j+.5)*span/10,.86),(.06,span/10-.016,.78),'Ceramic' if zone==0 else 'Enamel')
  for z in [1.29,1.36]:tube((side*5.11,y,z),(side*5.11,y+span,z),.026,'Brass',7)
  for z,rr,m in [(2.87,.13,'Oxide'),(3.24,.20,'Iron'),(3.65,.075,'Brass')]:
   x=side*(5.10-(z-2.7)*.35)
   tube((x,y,z),(x,y+span,z),rr,m,14)
   for at in [.16,3.8]:tube((x,y+at-.04,z),(x,y+at+.04,z),rr+.038,'Oxide',14)
  # Threaded cable trays run down one side of the vault.
  if side==-1:
   for j in range(4):
    pts=[(-4.16+j*.096,y+span*i/8,4.34-.24*sin(i*pi/8)-.035*j) for i in range(9)]
    cable(pts,.028,'Cable')
 # Poured lining and rolled steel ribs; occasional missing concrete reveals reinforcement.
 for z in range(19):
  if zone==2 and z in ((bay*3)%14+2,(bay*3)%14+3):
   arch(y,span,5.66,5.82,'Spall',z*pi/19,(z+1)*pi/19,2)
   for f in [.14,.46,.8]:
    a=(z+f)*pi/19;x=5.45*cos(a);zz=2.65+5.45*.84*sin(a)
    tube((x,y,zz),(x,y+span,zz),.025,'Oxide',6)
  else:arch(y,span,5.35,5.49,'Concrete',z*pi/19,(z+1)*pi/19,2)
 arch(y,.25,5.08,5.35,'Oxide')
 for off in [-.035,.235]:arch(y+off,.058,4.99,5.32,'Iron')
 for side in (-1,1):
  box((side*5.20,y+.12,1.33),(.37,.28,2.67),'Iron')
  for z in [.18,1.14,2.5]:
   for off in [-.06,.26]:
    tube((side*5.02,y+off,z),(side*4.94,y+off,z),.049,'Brass',6)
 # Hanging destination blades have distinct faces for riders travelling in either direction.
 if zone==0 and bay%2==0 or bay in [7,10,13]:
  idx=([0,4,2,0,6,4,2,7][(bay+8)%8] if zone==0 else {7:8,10:10,13:12}[bay])
  cx=(-1 if bay%4==0 else 1)*.78;cz=4.35
  for dx in [-1.46,1.46]:
   tube((cx+dx,mid,cz+.55),(cx+dx,mid,6.69),.033,'Iron',8)
  box((cx,mid,cz),(3.55,.18,1.38),'Iron')
  plate((cx,mid+.108,cz),(-1,0,0),3.50,1.33,idx)
  plate((cx,mid-.108,cz),(1,0,0),3.50,1.33,idx)
 # Recesses in the public concourse carry shuttered trade windows and brass counter rails.
 if zone==0:
  for side in (-1,1):
   idx=([1,3,5,0,2,4] if side==-1 else [6,2,4,3,1,5])[(bay+6)%6]
   box((side*5.01,mid,1.8),(.18,3.64,2.6),'Iron')
   for j in range(14):
    box((side*4.89,mid,1.12+j*.091),(.088,3.28,.066),'Enamel' if j%3 else 'Iron')
   for j in [-1,1]:box((side*4.85,mid+j*1.76,1.71),(.26,.13,2.77),'Oxide')
   box((side*4.70,mid,.96),(.58,3.54,.13),'Iron')
   plate((side*4.82,mid,2.93),(0,-side,0),3.39,1.15,idx)
   hue='Rose' if idx in [1,5] else 'Teal' if idx in [0,3,4] else 'Honey'
   tube((side*4.78,mid-1.69,2.29),(side*4.78,mid+1.69,2.29),.032,hue)
   fixture((side*4.56,mid,2.58),hue,370,5.5)
 else:
  side=(-1 if bay%2 else 1)
  if bay%3!=1:
   idx=([7,8,9,11] if zone==1 else [10,12,13,14])[bay%4]
   plate((side*5.01,mid+.19,2.07),(0,-side,0),1.95,.91,idx)
  # Severe diagonal fissures with several hairline branches.
  for j in range(3 if zone==2 else 1):
   side2=side*(-1 if j%2 else 1);cy=mid+rng.uniform(-1.35,1.35);zz=rng.uniform(1.9,2.68)
   pts=[(side2*5.19,cy+(i*.108)+.09*sin(i*2.3+j),zz-.13*i) for i in range(9)]
   cable(pts,.012,'Cable',5)
 if bay%3==1 or bay in [2,15]:
  side=1 if bay%2 else -1; pos=(side*4.84,mid,2.18);fans.append(list(pos))
  # Circular intake in a flange, wire guard and grille fixed to the wall.
  tube((side*5.17,mid,2.18),(side*4.94,mid,2.18),1.10,'Oxide',36)
  tube((side*4.94,mid,2.18),(side*4.89,mid,2.18),.955,'Cable',36)
  for rr in [.39,.62,.88,1.02]:
   pts=[(side*4.64,mid+rr*cos(j*2*pi/40),2.18+rr*sin(j*2*pi/40)) for j in range(41)]
   cable(pts,.011 if rr<1 else .04,'Iron',5)
  for j in range(8):
   a=j*pi/4;tube((side*4.63,mid+.29*cos(a),2.18+.29*sin(a)),(side*4.63,mid+cos(a),2.18+sin(a)),.014,'Iron',6)
  fixture((side*3.8,mid-.55,2.8),'Ice',650,4.6,'spot',(side*4.85,mid,2.0))
 # Distinct pools of light at ceiling and wall heights; the dead line has gaps.
 side=(-1 if bay%2 else 1)
 hue=('Teal' if bay%3 else 'Honey') if zone==0 else ('Ice' if bay%3!=1 else 'Honey') if zone==1 else ('Ice' if bay%3 else 'RustLight')
 if zone<2 or bay%3!=1:
  x=side*2.30; zz=6.13
  box((x,mid,zz),(.56,1.63,.115),'Iron')
  for dx in [-.14,.14]:
   tube((x+dx,mid-.70,zz-.08),(x+dx,mid+.70,zz-.08),.045,hue)
  fixture((x,mid,zz-.17),hue,3200 if zone<2 else 2500,10,'spot',(-side*1.6,mid+1.0,0))
 if bay%2==1:
  xx=-side*4.83;hue2='Honey' if zone<2 else 'RustLight'
  box((xx,mid-.72,1.80),(.22,.49,.43),'Iron')
  tube((xx-side*.15,mid-.85,1.79),(xx-side*.15,mid-.60,1.79),.082,hue2)
  fixture((xx-side*.40,mid-.72,1.78),hue2,420 if zone<2 else 240,6.1)
 # Individual pools merge near the condemned gate; keep a raised central pedestrian path.
 for j in range(3 if zone==0 else 5):
  waterx=(-1 if j%2 else 1)*rng.uniform(1.23,4.38); wet(waterx,y+rng.uniform(.45,4.7),rng.uniform(.26,.94)*(1+zone*.21),rng.uniform(.46,1.55))
 for j in range(8+zone*24):
  xx=rng.uniform(2.40,5.01)*(-1 if j%2 else 1); rubble(xx,y+rng.uniform(.15,5.02),rng.uniform(.045,.17+zone*.12))
 # Broken cable loops and detached rebar hang below the late vault.
 if zone>0 and bay%2==0:
  for j in range(3):
   start=-4.4+j*.09; dep=(1.08 if zone==1 else 1.95)+j*.06
   pts=[(start+4.0*i/16,mid+.7*sin(i*pi/16),5.2+.97*i/16-dep*sin(i*pi/16)) for i in range(17)]
   cable(pts,.025,'Cable',6)
 # A bank of municipal CRT relays catches the stranger's reflection.
 if bay in [5,9,12,15]:
  side=-1 if bay!=12 else 1
  zz=1.75;cx=side*4.76
  box((cx,mid,zz),(.45,2.32,1.44),'Iron')
  box((side*4.49,mid,zz),(.12,2.17,1.28),'Oxide')
  cent=V((side*4.406,mid,zz)); right=V((0,-side,0)); up=V((0,0,1))
  p=[cent+right*a*1.98+up*b*1.04 for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
  g.face(p,'GhostGlass',[(0,0),(1,0),(1,1),(0,1)])
  for j in range(5):
   tube((side*4.41,mid+.95-j*.104,zz-.66),(side*4.39,mid+.95-j*.104,zz-.66),.023,'Teal' if j<3 else 'Honey',7)
 if bay in [3,8,12]:
  # Scale and overhead silhouettes of working crossovers.
  zz=4.63
  for yy in [y+.8,y+1.72]:
   tube((-5,yy,zz),(5,yy,zz),.11,'Oxide')
   tube((-4.7,yy,zz+.78),(4.7,yy,zz+.78),.035,'Iron')
   for j in range(10):tube((-4.5+j,yy,zz),(-4.5+j,yy,zz+.78),.019,'Iron')
  for j in range(53):box((-4.75+j*.181,y+1.26,zz+.075),(.09,1.20,.06),'Iron')
 g.save('SM_DT_Bay_'+str(bay+5).zfill(2))
# Blind end of the headrace. Polygonal shutters sit inside a bolted pressure ring.
g=Batch();ey=93.05;cz=2.97
box((0,ey+.67,3.35),(11.4,.75,6.72),'Spall')
tube((0,ey+.20,cz),(0,ey,cz),2.89,'Oxide',64)
tube((0,ey-.01,cz),(0,ey-.15,cz),2.57,'Iron',64)
for j in range(12):
 a=j*pi/6
 def q(r,angle,depth):return (r*cos(angle),ey+depth,cz+r*sin(angle))
 verts=[q(.42,a+.40,-.22),q(2.46,a,-.22),q(2.46,a+.49,-.22),q(.42,a+.85,-.22)]
 g.face(verts,'Enamel' if j%3 else 'Oxide')
 tube(q(.44,a+.41,-.24),q(2.46,a,-.24),.027,'Brass',7)
 k=q(2.72,a,-.10);tube(k,(k[0],ey-.17,k[2]),.078,'Brass',6)
 if j%3==0:
  cable([q(2.70,a+d/100,-.16) for d in range(0,35,3)],.043,'Honey')
tube((0,ey-.10,cz),(0,ey-.28,cz),.43,'Cable',32)
tube((0,ey-.29,cz),(0,ey-.31,cz),.14,'RustLight',32)
g.save('SM_DT_Bulkhead')
(s/'fixtures.json').write_text(json.dumps(dict(lights=lights,plates=plates,fans=fans)))
