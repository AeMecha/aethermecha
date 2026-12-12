import math,sys,random,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geography import ROOT,cliff_z
from littoral_ground import ys,ds,shore,height
from math import sin,cos,pi
from mathutils import Vector
from mathutils import noise
bpy.ops.wm.read_factory_settings(use_empty=True)
scope={'__file__':str(Path(__file__).with_name('flora.py'))}
exec(Path(__file__).with_name('flora.py').read_text().split('for variant in range(3):')[0],scope)
def surface(a,t):
 # A bluff made of gently dipping beds. Weathering undercuts the softer layers and
 # leaves a squared-off headland with a turf lip. Joints break at different positions in each bed.
 n=1+.037*cos(4*a+.4)+.011*sin(9*a+.9)
 dip=.018*sin(2*a+.6)+.013*sin(4*a)
 h=t+dip
 # Regional erosion follows a few broad beds; fine striation comes from the mineral scan.
 beds=.011*math.tanh(2.0*sin(h*38+1.15*sin(a*2.1)+.7*sin(h*15)))+.0035*sin(h*94+.9*sin(a*3.8))
 joint=math.exp(-((sin(46*a+.7*sin(9*a)+1.05*math.floor(h*6)))/.23)**2)
 r=.92+.101*t+.044*math.sin(t*5.7)+beds-.010*joint+.010*sin(18*a+h*3)
 r-=.077*math.exp(-((t-.63)/.14)**2)
 r+=.046*math.exp(-((t-.955)/.042)**2)
 c,s=cos(a),sin(a)
 x=625+1100*r*n*math.copysign(abs(c)**.77,c)
 y=3100+750*r*n*math.copysign(abs(s)**.77,s)
 return Vector((x,y,cliff_z(x,y)-630*(1-t)+4*(1-t)*sin(13*a)))
scope['reset'](); rows=[]
for l in range(154):
 t=l/153;row=[]
 for j in range(320):
  a=2*pi*j/320;row.append(scope['vertex'](surface(a,t)))
 if rows:
  for j in range(320):
   k=(j+1)%320;scope['polygon']((rows[-1][j],rows[-1][k],row[k],row[j]),0)
 rows.append(row)
for l in range(1,25):
 ring=[];r=1-l/25.
 for j in range(320):
  v=surface(j*2*pi/320,1);x=625+(v.x-625)*r;y=3100+(v.y-3100)*r
  ring.append(scope['vertex']((x,y,cliff_z(x,y))))
 for j in range(320):
  k=(j+1)%320;scope['polygon']((row[j],row[k],ring[k],ring[j]),1 if l>2 else 0)
 row=ring
center=scope['vertex']((625,3100,cliff_z(625,3100)))
for j in range(320):scope['polygon']((row[j],row[(j+1)%320],center),1)
# Close the bedrock for the eroded through-arch boolean. Use rock geometry alone
# for the difference; scattered stones and the grass remain separate closed islands.
scope['polygon'](tuple(reversed(rows[0])),0)
scope['write']('SM_BeddedPromontory',['Saltrock','Maritime turf'],True)
mass=bpy.context.view_layer.objects.active
import bmesh
bm=bmesh.new();bm.from_mesh(mass.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(mass.data);bm.free()
def arch_center(y):return -204+.215*(y-3100.)
def arch_profile(theta,y):
 spread=218+13*sin(theta*3+.63)+10*cos(theta*2)+.008*(y-3100)
 return (arch_center(y)+spread*cos(theta),y,4+327*sin(theta)+10*sin(3*theta+.29)+6*sin(5*theta-.8))
scope['reset']()
rings=[]
for y in (1480.,2310.,2680.,3150.,3570.,3910.,4670.):
 loop=[scope['vertex'](arch_profile(j*2*pi/100,y)) for j in range(100)]
 if rings:
  for j in range(100):scope['polygon']((rings[-1][j],rings[-1][(j+1)%100],loop[(j+1)%100],loop[j]),0)
 rings.append(loop)
scope['polygon'](tuple(reversed(rings[0])),0);scope['polygon'](rings[-1],0)
me=bpy.data.meshes.new('Sea erosion');me.from_pydata(scope['vertices'],[],scope['faces']);me.update()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
cut=bpy.data.objects.new('Eroded current channel',me);bpy.context.collection.objects.link(cut)
mod=mass.modifiers.new('Through passage','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
bpy.context.view_layer.objects.active=mass;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
# The centre ray must traverse both portals without hitting a floor or a rock wall.
from mathutils.bvhtree import BVHTree
bm=bmesh.new();bm.from_mesh(mass.data);tree=BVHTree.FromBMesh(bm)
for z in (75.,165.,245.):
 near=Vector((arch_center(4550)/100,-45.5,z/100));far=Vector((arch_center(1660)/100,-16.6,z/100))
 assert tree.ray_cast(near,(far-near).normalized(),(far-near).length)[0] is None
bm.free()
scope['reset']()
rng=random.Random(917)
for k in range(39):
 a=rng.uniform(1.5,4.75);p=surface(a,.17);out=Vector((cos(a),sin(a),0))
 p+=out*rng.uniform(14,92);p.z=-3;rad=rng.uniform(13,48);top=rng.uniform(16,54);rings=[]
 for layer,(fac,z) in enumerate([(1.,-13),(.96,5),(.81,top*.78),(.61,top)]):
  loop=[]
  for j in range(7):
   ang=j*2*pi/7+.12*sin(k);q=p+Vector((cos(ang)*fac*rad,sin(ang)*fac*rad*.75,z+3*sin(j+k)))
   loop.append(scope['vertex'](q))
  if rings:
   for j in range(7):scope['polygon']((rings[-1][j],rings[-1][(j+1)%7],loop[(j+1)%7],loop[j]),0)
  rings.append(loop)
 scope['polygon'](loop,0)
# Exposed, jointed blocks interrupt the soft turf at the clifftop.
for i in range(142):
 a=rng.uniform(0,2*pi);edge=surface(a,1);r=rng.uniform(.89,.998)
 x=625+(edge.x-625)*r;y=3100+(edge.y-3100)*r;z=cliff_z(x,y)-2
 ra=rng.uniform(6,24);rb=ra*rng.uniform(.78,1.7);hh=rng.uniform(2.8,11);ang=rng.uniform(-.18,.18)
 layers=[]
 for k,(scale,up) in enumerate([(1.,-1),(.97,hh*.67),(.78,hh)]):
  corners=[]
  for dx,dy in ((-.80,-1),(.63,-1),(1,-.63),(1,.77),(.60,1),(-.91,1),(-1,.51),(-1,-.62)):
   u=dx*ra*scale;v=dy*rb*scale
   corners.append(scope['vertex']((x+u*cos(ang)-v*sin(ang),y+v*cos(ang)+u*sin(ang),z+up+u*.041+v*.026)))
  if layers:
   for j in range(8):scope['polygon']((layers[-1][j],layers[-1][(j+1)%8],corners[(j+1)%8],corners[j]),0)
  layers.append(corners)
 scope['polygon'](corners,0)
# Salt-tolerant turf, interspersed with bare patches of limestone.
for i in range(4600):
 a=rng.uniform(0,2*pi);edge=surface(a,1);r=.971*math.sqrt(rng.random())
 x=625+(edge.x-625)*r;y=3100+(edge.y-3100)*r
 if math.sin(x*.021)+math.sin(y*.035+x*.013)<-.68:continue
 z=cliff_z(x,y)-.9
 for j in range(5):
  theta=rng.uniform(0,2*pi);dx=cos(theta);dy=sin(theta);h=rng.uniform(3,9)
  xx=x+rng.uniform(-3.5,3.5);yy=y+rng.uniform(-3.5,3.5)
  w=rng.uniform(.40,1.05)
  l=scope['vertex']((xx-w*dy,yy+w*dx,z));rr=scope['vertex']((xx+w*dy,yy-w*dx,z))
  t=scope['vertex']((xx+h*(.25+.45*dx),yy+h*.41*dy,z+h))
  scope['polygon']((l,rr,t),1)
scope['write']('Promontory vegetation and rubble',['Saltrock','Maritime turf'],True)
green=bpy.context.view_layer.objects.active
bpy.ops.object.select_all(action='DESELECT');green.select_set(True);mass.select_set(True);bpy.context.view_layer.objects.active=mass;bpy.ops.object.join()
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source/SM_BeddedPromontory.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
(ROOT/'Source/Promontory vegetation and rubble.fbx').unlink(missing_ok=True)
scope['reset']();rng=random.Random(4041)
for i in range(35):
 anchor=rng.uniform(0,2*pi);phase=rng.random()*2*pi;length=rng.uniform(.29,1);freq=rng.uniform(5,10)
 def vine(u,branch=0):
  a=anchor+.032*sin(phase+u*freq)+.022*sin(u*2.6+phase)+.052*u+branch
  t=1-length*u
  pt=surface(a,t);pt+=Vector((cos(a),sin(a),0))*(2.9+1.4*sin(8*u+phase))
  return pt
 for k,reach in [(0,1),(1,.28),(2,.34),(3,.19)]:
  start=0 if k==0 else .13+k*.132
  pts=[];rr=[]
  for m in range(91 if k==0 else 33):
   t=m/(90 if k==0 else 32);u=start+reach*t
   p=vine(u,0 if k==0 else (-1)**k*.064*sin(t*1.4));pts.append(p);rr.append((1.56 if not k else .72)*(1-.78*t))
  # Vines terminate at the lip of the actual opening.
  valid=next((j for j,p in enumerate(pts) if ((p.x-arch_center(p.y))/221)**2+((p.z-4)/338)**2<1.05),len(pts))
  pts=pts[:valid];rr=rr[:valid]
  if len(pts)<2:continue
  scope['tube'](pts,rr,0,7)
  # Fine luminous tissue exposed along the seaward side of the darker violet bark.
  outward=Vector((cos(anchor),sin(anchor),0))
  scope['tube']([p+outward*r*.82 for p,r in zip(pts,rr)],[r*.54 for r in rr],1,6)
scope['write']('SM_PromontoryVines',['Rind','Filament'],True)
scope['reset']()
for j,y in enumerate(ys):
 for i,d in enumerate(ds):
  x=shore(y)+d;n=scope['vertex']((x,y,height(x,y)))
  if j and i:
   w=len(ds);scope['polygon']((n-w-1,n-w,n),0);scope['polygon']((n-w-1,n,n-1),0)
scope['write']('SM_SupportedStrand',['Sand'],True)
