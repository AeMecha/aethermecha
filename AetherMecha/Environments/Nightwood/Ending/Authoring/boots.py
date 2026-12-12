"""Build the coast wardrobe on Lhaeira's fitted dance rig, in centimetres."""
import bpy, math, json
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
here=Path(__file__).resolve().parent
dest=here.parent/'Source'
previous=here.parents[2]/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_sleeves.py'
source=previous.read_text()
# Run the existing fitted-sleeve pass on its normal Blender source, before it joins the body.
scope={'__file__':str(previous),'__name__':'coast_wardrobe'}
prefix,export=source.split('# Preserve the source export',1)
exec(compile(prefix,str(previous),'exec'),scope)
arm=scope['arm'];body=scope['body']
for obj in list(bpy.context.scene.objects):
 if obj.name.startswith(('Leather gaiter ','Boot strap ','Boot buckle ','Boot vamp ','Boot welt ','Sole cap ','Stacked boot heel ','Toe sole ')):
  bpy.data.objects.remove(obj,do_unlink=True)
bodytree=BVHTree.FromPolygons([body.matrix_world@v.co for v in body.data.vertices],[list(p.vertices) for p in body.data.polygons])
names=['Tide_Calfskin','Tide_Burnished','Tide_Stitch','Tide_Cord','Tide_Nickel','Tide_Rubber','Tide_Lining']
N=64
LTH,PAT,THR,CORD,STEEL,RUB,LIN=range(7)
sole_vertices={}
def pwr(x,p):return math.copysign(abs(x)**p,x)
def blend(z):t=max(0,min(1,(z-9)/8.3));return t*t*(3-2*t)
for side,sign in [('L',1),('R',-1)]:
 vertices=[];faces=[];materials=[];weights=[];sole_vertices['J_Bip_'+side+'_Foot']=[]
 def vert(p):
  vertices.append(tuple(v*.01 for v in p));weights.append(blend(p[2]));return len(vertices)-1
 def face(row,m):faces.append(tuple(row));materials.append(m)
 def skin(rows,m,loop=True,caps=False):
  rings=[[vert(p) for p in row] for row in rows]
  for first,second in zip(rings,rings[1:]):
   for k in range(len(first) if loop else len(first)-1):
    l=(k+1)%len(first);face((first[k],first[l],second[l],second[k]),m)
  if caps:face(rings[0][::-1],m);face(rings[-1],m)
 def tube(path,r,m,loop=False,n=7):
  path=list(map(Vector,path))
  if loop:path.append(path[0])
  rings=[]
  for i,v in enumerate(path):
   diff=path[(i+1)%(len(path)-1)]-path[(i-1)%(len(path)-1)] if loop else path[min(i+1,len(path)-1)]-path[max(0,i-1)]
   d=diff.normalized();b=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))).normalized();c=d.cross(b)
   rings.append([v+r*(cos(j*2*pi/n)*b+sin(j*2*pi/n)*c) for j in range(n)])
  skin(rings,m)
 def circ(fun,steps=N):return [fun(2*pi*j/steps) for j in range(steps)]
 cx=sign*4.78
 def last(a,z,bulge=0):
  # Last widens around the toe box then draws in toward the ball of the ankle.
  zs=[1.2,3.0,3.8,4.2,5.7,6.9,7.8,9.2,11.3,13.3,15.3]
  width=np.interp(z,zs,[4.75,4.76,4.72,4.48,4.45,4.22,4.04,3.86,3.63,3.45,3.45])
  toe=np.interp(z,zs,[-14.3,-14.4,-14.36,-14.02,-13.88,-13.30,-11.88,-8.4,-4.4,-2.3,-1.65])
  heel=np.interp(z,zs,[6.65,6.78,6.75,6.52,6.45,6.48,6.47,6.53,6.44,6.42,6.5])
  cy=(toe+heel)/2;ry=(heel-toe)/2
  return Vector((cx+(width+bulge)*pwr(sin(a),.77),cy-(ry+bulge)*pwr(cos(a),.77),z))
 def shaft(a,z,margin=.0):
  c=Vector((sign*(4.88+.033*(z-13)),np.interp(z,[9,14,22,34],[1.95,2.35,3.05,4.0]),z))
  v=Vector((sin(a),-cos(a),0));r=np.interp(z,[9,13,17,23,29,35],[3.60,3.56,3.43,3.58,3.99,4.36])
  ry=r*np.interp(z,[9,17,35],[1.27,1.18,1.19])
  extent=1/math.sqrt((v.x/r)**2+(v.y/ry)**2)
  if z>18.5:
   hit,*_=bodytree.ray_cast((c+v*7.0)*.01,-v,.12)
   if hit is not None:
    radial=(hit*100-c).dot(v)
    if .6<radial<6.5:extent=max(extent,radial+.28)
  return c+v*(extent+margin)
 # Flat lugged platform, separately rounded edge and welt.
 skin([circ(lambda a,z=z:last(a,z,b)) for z,b in [(1.52,0),(1.66,.11),(2.77,.19),(3.66,.19),(3.85,.08)]],RUB,caps=True)
 for i in range(32):
  a=2*pi*i/32;da=.065
  corners=[(a-da,-.88),(a+da,-.88),(a+da,.025),(a-da,.025)]
  rings=[]
  for z,k in [(1.01,-.10),(1.09,0),(1.63,0)]:
   q=[last(ang,z,offset+k) for ang,offset in corners];rings.append(q)
   if z==1.01:sole_vertices['J_Bip_'+side+'_Foot'] += [[v.x,-v.y,v.z] for v in q]
  skin(rings,RUB,caps=True)
 skin([circ(lambda a,z=z:last(a,z,.16)) for z in (3.62,3.82,4.02,4.15)],PAT)
 tube(circ(lambda a:last(a,4.01,.20)),.067,THR,True)
 # Full rounded leather upper. Cap seam follows the toe box and bends away from the vamp.
 skin([circ(lambda a,z=z:last(a,z)) for z in (4,4.35,4.9,5.6,6.35,6.95,7.55,8.3,9.1,10,11.1,12.2,13.4,14.5)],LTH,caps=True)
 cap=[last(a,4.16+3.48*max(0,cos(a))**.78,.062) for a in np.linspace(-pi*.496,pi*.496,58)]
 tube(cap,.095,PAT);tube([v+Vector((0,-.015,.17)) for v in cap],.038,THR)
 # Open front quarters overlap the padded tongue. Body skin is under the collar only.
 def top(a):return 33.95+1.04*cos(a)-.48*cos(2*a)
 for u0,u1,m,extra in [(-.64,.64,LIN,.045),(.43,2*pi-.43,LTH,.14)]:
  skin([[shaft(a,10.8+(top(a)-10.8)*v,extra) for a in np.linspace(u0,u1,55)] for v in np.linspace(0,1,25)],m,False)
 for a in (.43,-.43):
  tube([shaft(a,v,.21) for v in np.linspace(11.35,top(a),42)],.090,PAT)
  tube([shaft(a+(.038 if a>0 else -.038),v,.24) for v in np.linspace(11.6,top(a)-.3,46)],.039,THR)
 tube(circ(lambda a:shaft(a,top(a),.14)),.155,LIN,True)
 tube(circ(lambda a:shaft(a,top(a)-.30,.19)),.040,THR,True)
 # Side zipper: two welt cords, individual metal teeth, and a metal pull tab.
 za=sign*1.63
 for shift in (.040,-.040):
  tube([shaft(za+shift,v,.26) for v in np.linspace(13.45,33.55,55)],.115,PAT)
 for i,z in enumerate(np.arange(13.65,33.48,.265)):
  tube([shaft(za-.029,z,.40),shaft(za+.03,z+.085,.41)],.067,STEEL,n=5)
 tube([shaft(za-.038,33.3,.43),shaft(za-.061,32.25,.67),shaft(za+.062,32.25,.67),shaft(za+.042,33.3,.43)],.09,STEEL,True)
 def eye(a,z):
  base=shaft(a,z,.26);t=Vector((cos(a),sin(a),0));up=Vector((0,0,1))
  tube([base+.327*(t*cos(q)+up*sin(q)) for q in np.linspace(0,2*pi,17)[:-1]],.088,STEEL,True)
 for z in (12.6,15.55,18.55,21.62,24.60,27.65,30.62,33.21):
  eye(-.55,z);eye(.55,z)
 for i,(z1,z2) in enumerate(zip((12.6,15.55,18.55,21.62,24.60,27.65,30.62),(15.55,18.55,21.62,24.60,27.65,30.62,33.21))):
  for signlace in (-1,1):
   knots=[]
   for t in np.linspace(0,1,19):
    a=.55*signlace*(1-2*t);z=z1+(z2-z1)*t-.20*sin(pi*t)
    knots.append(shaft(a,z,.38+(.22 if signlace==1 else .035)*sin(pi*t)))
   tube(knots,.172,CORD,n=8)
 def belt(zfun,width,offset):
  skin([circ(lambda a:shaft(a,zfun(a)+width*t,offset+.085*sin((t+.5)*pi))) for t in (-.5,-.46,0,.46,.5)],PAT)
  for t in (-.43,.43):tube(circ(lambda a:shaft(a,zfun(a)+width*t,offset+.105)),.052,THR,True)
 upper=lambda a:28.3+.46*cos(a+.36);belt(upper,4.2,.74)
 harness=lambda a:14.3+1.19*cos(a)-.50*sign*sin(a);belt(harness,1.5,.64)
 def buckle(at,a,z,wide,high):
  # Rounded rectangular steel frame tangent to its strap with a separate single prong.
  seq=[]
  for xx,yy,first in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
   for degrees0 in np.linspace(first,first+90,6):
    rx=xx*(wide/2-.24)+.24*cos(math.radians(degrees0));rz=yy*(high/2-.24)+.24*sin(math.radians(degrees0))
    seq.append(at(a+rx/4.35,z+rz))
  tube(seq,.153,STEEL,True,n=9)
  tube([at(a-.21,z),at(a+.22,z+.04)],.112,STEEL)
 buckle(lambda a,z:shaft(a,z,1.09),sign*1.10,upper(sign*1.10),2.55,4.42)
 buckle(lambda a,z:shaft(a,z,.91),sign*2.04,harness(sign*2.04),1.52,1.73)
 for i in range(4):
  a=sign*(.34-i*.31);z=upper(a)
  tube([shaft(a+.054*cos(q),z+.25*sin(q),.91) for q in np.linspace(0,2*pi,17)[:-1]],.075,STEEL,True)
 # Broad instep strap hugs the toe-box last with its buckle facing the outer side.
 def instep(a):return 7.6+2.0*cos(a)+.67*sin(a)*sign
 skin([circ(lambda a:last(a,instep(a)+t*2.65,.34+.06*cos(t*pi))) for t in (-.5,-.45,0,.45,.5)],PAT)
 for t in (-.44,.44):tube(circ(lambda a:last(a,instep(a)+t*2.65,.44)),.047,THR,True)
 buckle(lambda a,z:last(a,z,.57),sign*1.07,instep(sign*1.07),2.05,2.82)
 ring_center=shaft(sign*1.25,13.9,.83)
 def orbit(q):return ring_center+Vector((.04*sign*cos(q),1.43*cos(q),1.61*sin(q)))
 tube([orbit(q) for q in np.linspace(0,2*pi,41)[:-1]],.166,STEEL,True,n=9)
 for v in (0,1):
  b=ring_center+Vector((0,-.59,-1.1))
  end=last(sign*1.12,instep(sign*1.12)+.72,.53) if not v else shaft(sign*.48,16.0,.72)
  e=(b-end).normalized();wid=Vector((0,e.z,-e.y)).normalized()*.50
  skin([[end.lerp(b,float(t))-wid,end.lerp(b,float(t))+wid] for t in np.linspace(0,1,14)],PAT,False)
 mesh=bpy.data.meshes.new('Harness boot '+side);mesh.from_pydata(vertices,[],faces);mesh.update()
 obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj)
 for name in names:obj.data.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
 for poly,m in zip(mesh.polygons,materials):poly.material_index=m;poly.use_smooth=True
 for part in ('Foot','LowerLeg'):obj.vertex_groups.new(name='J_Bip_'+side+'_'+part)
 for i,w in enumerate(weights):
  if w<1:obj.vertex_groups[0].add([i],1-w,'REPLACE')
  if w>0:obj.vertex_groups[1].add([i],w,'REPLACE')
 obj.parent=arm;mod=obj.modifiers.new('Follow foot and ankle','ARMATURE');mod.object=arm
 # Recalculate the outward winding, including the platform and closed hardware.
 import bmesh
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
 print('COAST_BOOT',side,len(vertices),len(faces))
(dest/'boot_treads.json').write_text(json.dumps(sole_vertices,separators=(',',':')))
scope['out']=dest/'SK_Lhaeira_Tide.fbx'
exec(compile(export[export.index('face=bpy'):],str(previous),'exec'),scope)
