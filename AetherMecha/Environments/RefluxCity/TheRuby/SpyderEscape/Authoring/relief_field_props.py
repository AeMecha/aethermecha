"""Camera-facing cast shells, worn edge reveals, recessed glass and cable surgery for Lock Nine."""
from pathlib import Path
from math import sin,cos,pi
import math,random,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent;lib=here.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(lib)};exec(lib.read_text().split('b=Mesh()')[0],env);D=here.parent/'Source/Relief';env['src']=D;Mesh=env['Mesh']
m=Mesh()
def profile(section,width,mat,offset=0,bevel=.006):
 # Loft the prop's side silhouette with rounded edge catches.
 cy=sum(p[0] for p in section)/len(section);cz=sum(p[1] for p in section)/len(section);layers=[]
 for x,cut in [(-width,bevel),(-width+bevel,0),(width-bevel,0),(width,bevel)]:
  layer=[]
  for y,z in section:
   d=math.hypot(y-cy,z-cz) or 1;layer.append((x+offset,y-(y-cy)*cut/d,z-(z-cz)*cut/d))
  layers.append(layer)
 area=sum(y*section[(i+1)%len(section)][1]-z*section[(i+1)%len(section)][0] for i,(y,z) in enumerate(section))
 if area<0:layers=[l[::-1] for l in layers]
 m.poly(layers[0][::-1],mat);m.poly(layers[-1],mat)
 for a,b in zip(layers,layers[1:]):
  for i in range(len(a)):j=(i+1)%len(a);m.poly([a[i],a[j],b[j],b[i]],mat)
def sleeve(cx,cz,profile,mat,n=36):
 for (y,r),(yy,rr) in zip(profile,profile[1:]):
  for j in range(n):
   a=2*pi*j/n;b=2*pi*(j+1)/n
   m.poly([(cx+r*cos(a),y,cz+r*sin(a)),(cx+rr*cos(a),yy,cz+rr*sin(a)),(cx+rr*cos(b),yy,cz+rr*sin(b)),(cx+r*cos(b),y,cz+r*sin(b))],mat,smooth=True)
profile([(-.30,.032),(-.27,.054),(-.12,.053),(-.066,.041),(.29,.057),(.35,.025),(.32,-.031),(.10,-.052),(.015,-.039),(-.093,-.008),(-.23,-.065),(-.29,-.067)],.034,'Graphite')
profile([(-.304,.04),(-.288,.037),(-.278,-.062),(-.298,-.08),(-.313,-.062)],.038,'Carbon',bevel=.005)
profile([(-.038,-.024),(.022,-.025),(-.004,-.127),(-.049,-.144),(-.059,-.126)],.022,'Carbon')
profile([(.125,-.027),(.184,-.029),(.171,-.112),(.14,-.164),(.091,-.151),(.114,-.101)],.024,'Graphite')
for j in range(3):profile([(.135+.015*j,-.048),(.140+.015*j,-.048),(.122+.014*j,-.133),(.117+.014*j,-.134)],.025,'Carbon',bevel=.001)
m.tube([(-.001,.001,-.089),(-.001,.050,-.090),(-.001,.069,-.070),(-.001,.073,-.034)],.006,'Alloy',8)
sleeve(0,.016,[(.23,.021),(.26,.027),(.636,.024),(.642,.029),(.711,.029),(.717,.019),(.717,.012),(.68,.012)],'Alloy')
sleeve(0,.016,[(.68,.012),(.671,.001)],'Carbon')
for y,r in [(.278,.052),(.413,.045),(.552,.038),(.655,.032)]:
 sleeve(0,.016,[(y-.01,r-.006),(y,r),(y+.013,r),(y+.017,r-.005)],'Graphite')
for side in (-1,1):
 for j in range(3):
  y=.263+j*.10;profile([(y,.057),(y+.093,.052),(y+.076,.026),(y+.017,.023),(y+.006,.008),(y-.006,.017)],.007,'Graphite',side*(.038-j*.0017),.002)
 for j in range(5):
  y=-.21+j*.017;profile([(y,.019),(y+.008,.020),(y+.002,-.018),(y-.005,-.018)],.002,'Carbon',side*.033,.001)
 profile([(-.072,.044),(.217,.050),(.178,.024),(.02,.016),(-.069,.021)],.003,'Alloy',side*.034,.001)
 for y in [-.057,.062,.176,.31,.49]:
  m.tube([(side*.034,y,.027),(side*.040,y,.027)],.004,'Alloy',10)
 for j in range(3):m.box((side*.040,.031+.012*j,.014),(.003,.007,.005),'Copper')
profile([(.027,.055),(.10,.058),(.094,.070),(.035,.069)],.026,'Carbon')
sleeve(0,.086,[(.027,.021),(.031,.024),(.110,.020),(.115,.018),(.115,.013),(.103,.013)],'Graphite')
sleeve(0,.086,[(.103,.013),(.101,.001)],'Glass')
m.save('SM_Rail_Carbine')
m=Mesh()
for j in range(6):
 x=.092*cos(j*pi/3);z=.092*sin(j*pi/3)
 sleeve(x,z,[(.53,.030),(.58,.042),(.81,.038),(.84,.032),(1.42,.032),(1.46,.040),(1.652,.039),(1.71,.035),(1.719,.030),(1.719,.022),(1.624,.019)],'Alloy')
 sleeve(x,z,[(1.624,.020),(1.616,.0002)],'Carbon')
 for y in (.84,.90,1.08,1.55):sleeve(x,z,[(y,.034),(y+.004,.037),(y+.012,.037),(y+.014,.034)],'Graphite',20)
for y in (.68,1.23,1.51):
 sleeve(0,0,[(y-.016,.131),(y,.149),(y+.042,.149),(y+.054,.131),(y+.053,.128),(y-.016,.128)],'Graphite',60)
 for k in range(12):
  a=pi*k/6;x=.144*cos(a);z=.144*sin(a)
  m.tube([(x,y+.015,z),(x*1.043,y+.015,z*1.043)],.009,'Copper' if k==0 else 'Alloy',8)
m.save('SM_Rail_Rotor')
# Follow the actual skull surface so the etched tracks stay sewn into the cranium.
raw=here.parents[1]/'SpyderTunnel/Source/SM_Stalker_Skull.fbx'
bpy.ops.import_scene.fbx(filepath=str(raw));ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
v=[(q.x,-q.y,q.z) for p in ob.data.vertices for q in [ob.matrix_world@p.co]]
tri=[p.vertices[:] for p in ob.data.polygons if ob.material_slots[p.material_index].name.split('.')[0]=='Ash']
tree=BVHTree.FromPolygons(v,tri)
def surf(x,z,lift=.0009):
 hit=tree.ray_cast(Vector((x,.40,z)),Vector((0,-1,0)),1)[0];return (x,hit.y+lift,z) if hit else None
m=Mesh();r=random.Random(42)
for side in (-1,1):
 for i in range(9):
  base=.023+i*.0109
  samples=[surf(side*(base+.016*sin(k*.17+i*.68)+k*.00033),.224-.0031*k-.0024*i) for k in range(33)]
  run=[p for p in samples if p]
  if len(run)<3:continue
  m.tube(run,.0019 if i in (2,7) else .00085,'Carbon' if i%3 else 'Alloy',7)
  if i%2==0:
   m.tube([(x+.0019,y+.0008,z) for x,y,z in run[2:-1]],.00069,'Ferrule',6)
  for j in range(4,len(run)-2,8):
   x,y,z=run[j];m.tube([(x-.0016,y+.001,z),(x+.0032,y+.001,z+.0007)],.00070,'Copper',6)
 for i in range(22):
  x=side*r.uniform(.072,.130);z=r.uniform(-.014,.073);pt=surf(x,z)
  if pt:m.bead(pt,.0018,.0014,.0012,'Ferrule')
m.save('SM_Rail_CranialLattice')

