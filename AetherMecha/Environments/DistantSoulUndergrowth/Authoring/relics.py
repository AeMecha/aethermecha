"""Broken pump-gallery masonry and branching root crowns, modelled in metres."""
import bpy,random,math
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos
from itertools import pairwise
src=Path(__file__).resolve().parents[1]/'Source'
rng=random.Random(1944)
def start():
 global v,faces,slots,rounds
 v=[];faces=[];slots=[];rounds=[]
def polygon(ids,mat,smooth=False):
 faces.append(tuple(ids));slots.append(mat);rounds.append(smooth)
def strip(rings,mat,smooth=False):
 first=len(v);n=len(rings[0])
 for ring in rings:v.extend(ring)
 polygon(reversed(range(first,first+n)),mat)
 for j in range(len(rings)-1):
  for i in range(n):
   a=first+j*n+i;b=first+j*n+(i+1)%n;polygon([a,b,b+n,a+n],mat,smooth)
 end=first+(len(rings)-1)*n;polygon(range(end,end+n),mat)
def block(cx,cy,z,w,d,h,mat,damage=.023):
 cham=min(.085,w*.1,d*.11);outline=[(-w/2+cham,-d/2),(w/2-cham,-d/2),(w/2,-d/2+cham),(w/2,d/2-cham),(w/2-cham,d/2),(-w/2+cham,d/2),(-w/2,d/2-cham),(-w/2,-d/2+cham)]
 rings=[]
 for elev,scale in [(z,.975),(z+min(.04,h*.22),1),(z+h-min(.045,h*.22),1),(z+h,.977)]:
  rings.append([(cx+x*scale+rng.uniform(-damage,damage),cy+y*scale+rng.uniform(-damage,damage),elev+rng.uniform(-damage,damage)) for x,y in outline])
 strip(rings,mat)
def tube(points,radii,mat,n=9):
 pts=list(map(Vector,points));rings=[]
 for i,(p,r) in enumerate(zip(pts,radii)):
  tangent=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
  a=tangent.cross(Vector((0,0,1)) if abs(tangent.z)<.87 else Vector((0,1,0))).normalized();b=tangent.cross(a).normalized()
  rings.append([tuple(p+r*(cos(2*pi*k/n)*a+sin(2*pi*k/n)*b)) for k in range(n)])
 strip(rings,mat,True)
def export(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 uv=me.uv_layers.new(name='Weathering in metres')
 for face in me.polygons:
  axis=max(range(3),key=lambda j:abs(face.normal[j]));uaxis,vaxis=((1,2),(0,2),(0,1))[axis]
  for loop in face.loop_indices:
   point=me.vertices[me.loops[loop].vertex_index].co
   uv.data[loop].uv=(point[uaxis]*.7,point[vaxis]*.7)
 materials=list(dict.fromkeys(slots))
 for k in materials:me.materials.append(bpy.data.materials.new(k))
 for p,m,r in zip(me.polygons,slots,rounds):p.material_index=materials.index(m);p.use_smooth=r
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
start()
# Voussoirs and their exposed iron liner sit over two mismatched courses of old masonry.
R=2.34;spring=2.32
for s in [-1,1]:
 x=s*(R+.27)
 block(x,0,-.33,1.44,1.58,.60,'Concrete')
 for tier in range(5):
  block(x+sin(tier+s)*.022,0,.25+tier*.414,1.02,1.15,.405,'Concrete' if tier%3 else 'Paving')
 block(x,0,2.22,1.26,1.4,.18,'Oxide')
 for j in range(3):
  tube([(x-.18+j*.17,-.61,.15),(x-.18+j*.17,-.61,2.31)],[.04,.04],'Iron')
 for j in range(4):block(x,-.639,.40+j*.45,.58,.09,.10,'Brass',.002)
for i in range(19):
 if i in (4,5):continue
 a,b=(i+.034)*pi/19,(i+.97)*pi/19
 rings=[]
 for ang in [a,(a+b)/2,b]:
  outer=R+.53+(.15 if i==9 else rng.uniform(-.025,.04))
  rings.append([(r*cos(ang),d,spring+r*sin(ang)) for r,d in [(R,-.59),(outer,-.66),(outer,.61),(R,.55)]])
 strip(rings,'Paving' if i%3==0 else 'Concrete')
for r,dep,mat,rad,segments in [(R-.035,-.52,'Iron',.084,[(0,59),(65,179)]),(R+.51,-.64,'Oxide',.059,[(4,177)]),(R+.13,-.66,'Brass',.028,[(13,36),(64,99),(110,159)]),(R+.18,-.69,'Amethyst',.012,[(15,26),(71,93),(141,156)])]:
 for a,b in segments:
  pts=[(r*cos(math.radians(th)),dep,spring+r*sin(math.radians(th))) for th in range(a,b+1,2)];tube(pts,[rad]*len(pts),mat)
for j in range(5):
 a=(4+.24*j)*pi/19
 tube([(r*cos(a),y,spring+r*sin(a)+z) for r,y,z in [(R+.13,-.51,0),(R+.15,-.78,-.13),(R+.05,-.83,-.33),(R-.06,-.79,-.47)]],[.024,.025,.019,.009],'Oxide')
export('SM_DS_PumpArcade')
start()
# Survivor of a buttress wall. Missing blocks leave a stepped, irregular silhouette.
for j in range(4):
 for i in range(5-j//2):
  if (i,j) in ((3,3),(0,2),(0,3)):continue
  x=(i-2)*.83+(j%2)*.34;z=j*.45
  block(x,0,z,.81,.83,.44,'Concrete' if (i+j)%4 else 'Paving')
for a in [-1.48,1.64]:
 block(a,0,-.09,.71,1.32,.37,'Paving')
 tube([(a,-.51,.18),(a,-.58,1.19),(a+.13,-.67,1.75),(a+.24,-.63,1.91)],[.055,.055,.044,.025],'Oxide')
for j in range(3):block(.50,-.49,.24+j*.36,1.01,.16,.09,'Iron',.009)
export('SM_DS_RetainingWall')
start()
# A twisted root fan and tapering lateral fibers. Violet sap follows selected bark ridges.
for root in range(9):
 ang=2*pi*(root+.17)/9;L=rng.uniform(1.7,3.4);hi=rng.uniform(.8,2.38)
 pts=[]
 for j in range(12):
  t=j/11;theta=ang+.32*sin(t*4+root);r=L*t**.70
  pts.append((r*cos(theta),r*sin(theta),hi*(1-t)**2+.075+.10*sin(t*9+root)*t))
 rad=[.21*(1-j/12)**1.4+.014 for j in range(12)];tube(pts,rad,'Bark',10)
 for k in [3,6]:
  bx,by,bz=pts[k];a=ang+(-1)**k*.74
  tube([(bx,by,bz),(bx+.35*cos(a),by+.35*sin(a),bz*.77),(bx+.91*cos(a+.21),by+.91*sin(a+.21),.06),(bx+1.2*cos(a+.38),by+1.2*sin(a+.38),.02)],[.095,.071,.032,.008],'Bark',8)
 if root%3!=1:
  tube([(a,b,c+r*.95) for (a,b,c),r in zip(pts[1:10],rad[1:10])],[.013]*8+[.005],'Sap',6)
export('SM_DS_RootCrown')
