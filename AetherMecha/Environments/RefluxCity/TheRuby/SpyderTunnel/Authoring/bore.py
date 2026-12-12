"""Flooded Ruby underworks and the nanite colony. Build in UE metres, +Y down the bore."""
from pathlib import Path
import random,math,bpy
from math import sin,cos,pi
from mathutils import Vector
src=Path(__file__).resolve().parents[1]/'Source';r=random.Random(997)
bpy.ops.wm.read_factory_settings(use_empty=True)
class Mesh:
    def __init__(self):self.p=[];self.f=[];self.m=[];self.uv=[];self.smooth=[]
    def poly(self,pts,mat,uv=None,smooth=False):
        i=len(self.p);pts=[Vector(p) for p in pts]
        for p in pts:self.p.append((p.x,-p.y,p.z))
        self.f.append(list(reversed(range(i,i+len(pts)))));self.m.append(mat);self.smooth.append(smooth)
        if not uv:
            n=(pts[1]-pts[0]).cross(pts[2]-pts[0]);axis=max(range(3),key=lambda x:abs(n[x]));u,v=((1,2),(0,2),(0,1))[axis]
            uv=[(p[u]*.62,p[v]*.62) for p in pts]
        self.uv.append(list(reversed(uv)))
    def box(self,c,size,mat):
        v=[Vector(c)+Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
        for ids in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)):self.poly([v[i] for i in ids],mat)
    def tube(self,path,radius,mat,N=10):
        pts=[Vector(p) for p in path];rings=[];old=None
        for i,p in enumerate(pts):
            ax=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            u=(old-ax*old.dot(ax)).normalized() if old is not None else ax.cross(Vector((0,0,1)) if abs(ax.z)<.91 else Vector((1,0,0))).normalized()
            v=ax.cross(u);old=u;rad=radius[i] if isinstance(radius,list) else radius
            rings.append([p+rad*(u*cos(2*pi*k/N)+v*sin(2*pi*k/N)) for k in range(N)])
        for i in range(1,len(rings)):
            for k in range(N):
                k1=(k+1)%N;self.poly([rings[i-1][k],rings[i-1][k1],rings[i][k1],rings[i][k]],mat,[(k/N,0),((k+1)/N,0),((k+1)/N,1),(k/N,1)],True)
        self.poly(rings[0][::-1],mat);self.poly(rings[-1],mat)
    def bead(self,c,rx,ry,rz,mat):
        v=[(c[0]+rx*cos(k*2*pi/5),c[1]+ry*sin(k*2*pi/5),c[2]) for k in range(5)]
        for k in range(5):
            self.poly([v[k],v[(k+1)%5],(c[0],c[1],c[2]+rz)],mat)
            self.poly([v[(k+1)%5],v[k],(c[0],c[1],c[2]-rz)],mat)
    def save(self,name):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.p,[],self.f);mesh.update();ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        slots=sorted(set(self.m))
        for n in slots:mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        uv=mesh.uv_layers.new(name='Masonry')
        for p,m,xy,s in zip(mesh.polygons,self.m,self.uv,self.smooth):
            p.material_index=slots.index(m);p.use_smooth=s
            for l,co in zip(p.loop_indices,xy):uv.data[l].uv=co
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
b=Mesh()
# Segmented, slightly irregular masonry vault with visible voussoirs and damp mortar.
def arch(th,y,rad):return (rad*cos(th),y,1.05+rad*sin(th)*1.04)
def block(a0,a1,y0,y1,rad,mat):
    ring=[arch(a0,y0,rad),arch(a1,y0,rad),arch(a1,y1,rad),arch(a0,y1,rad)]
    inner=[arch(t,y,rad+.072) for t,y in ((a0,y0),(a1,y0),(a1,y1),(a0,y1))]
    b.poly(ring,mat)
    for j in range(4):b.poly([ring[j],inner[j],inner[(j+1)%4],ring[(j+1)%4]],mat)
for j in range(82):
    y=-13+j*.46
    for k in range(25):
        t0=max(0,(k-.5*(j%2))*pi/24);t1=min(pi,(k+1-.5*(j%2))*pi/24)
        if t1<=t0:continue
        block(t0+.0013,t1-.0013,y+.004,y+.456,2.39+r.uniform(-.014,.014),r.choice(['Concrete','Concrete','Paving','GreyChip']))
    for side in (-1,1):
        b.box((side*2.47,y+.23,.52),(.17,.456,1.08),'Concrete')
for i in range(20):
    y=-12.7+i*1.92
    for k in range(24):block(k*pi/24,(k+1)*pi/24,y,y+.075,2.316,'Iron')
    for sg in (-1,1):b.box((sg*2.32,y+.037,.52),(.10,.11,1.12),'Iron')
# Trunk conduits, expansion flanges, brackets, scalloped inspection bays.
for side,zs in [(-1,[.77,1.16,1.49]),(1,[.55,1.26])]:
 for k,z in enumerate(zs):
    x=side*(2.18-.047*k);rad=(.104,.055,.042)[k]
    b.tube([(x,-13,z),(x,24.75,z)],rad,'Oxide',16)
    for j in range(14):
        y=-12+j*2.72
        b.tube([(x,y,z),(x,y+.053,z)],rad+.021,'Iron',18)
        b.box((x+.07*side,y,.5*(z+1.56)),(.14,.038,abs(1.56-z)+.04),'Iron')
for j in range(10):
    y=-12+j*3.65
    for k in range(3):
        b.tube([(-1.48+.057*k,y+3.65*t/16,2.83-.21*sin(pi*t/16)) for t in range(17)],.015,'Cable',7)
b.box((0,24.6,1.71),(5.,.26,3.7),'Coal')
for x in [i*.18 for i in range(-10,11)]:b.tube([(x,18,.02),(x,18,3.45)],.027,'Iron',8)
# Fixtures: wall mounting, short angled arm, enamel hood, red lens and protective cage.
lamps=[(-1,-6.4),(1,-2.4),(-1,1.35),(1,5.0),(-1,8.65),(1,12.45),(-1,16.2),(1,20.25)]
for side,y in lamps:
    x=side*2.04;z=1.89
    b.box((side*2.21,y,z+.03),(.15,.29,.35),'Iron');b.box((side*2.11,y,z+.125),(.29,.26,.043),'Iron')
    b.tube([(x,y-.115,z),(x,y+.115,z)],.068,'RedGlass',20)
    for off in [-.115,-.060,.00,.06,.115]:
        ring=[(x+.080*cos(2*pi*i/18),y+off,z+.080*sin(2*pi*i/18)) for i in range(19)]
        b.tube(ring,.005,'Iron',5)
    for h in [-.061,.061]:b.tube([(x-side*.054,y-.13,z+h),(x-side*.054,y+.13,z+h)],.006,'Iron',6)
b.box((0,5,-.035),(4.87,39,.12),'Ballast');b.save('SM_RubySump')
water=Mesh();water.poly([(-2.39,-13,.115),(2.39,-13,.115),(2.39,24.6,.115),(-2.39,24.6,.115)],'Flood');water.save('SM_SumpWater')
# A porous shell built from overlapping dark metallic grains, peeling into individual bugs.
g=Mesh()
def shell(c,radii,mat,lean=0.,N=12,M=7):
    rings=[]
    for j in range(M+1):
        lat=-pi/2+.004+(pi-.008)*j/M
        ring=[]
        for k in range(N):
            ang=k*2*pi/N
            x=radii[0]*cos(lat)*cos(ang);y=radii[1]*cos(lat)*sin(ang);z=radii[2]*sin(lat)
            ring.append((c[0]+x,c[1]+y*cos(lean)-z*sin(lean),c[2]+y*sin(lean)+z*cos(lean)))
        rings.append(ring)
    for l,h in zip(rings,rings[1:]):
        for k in range(N):g.poly([l[k],l[(k+1)%N],h[(k+1)%N],h[k]],mat,smooth=True)
# An uneven segmented spine. Overlapping steel lenticles share one pulsing silhouette.
for j in range(9):
    t=j/8;w=.17*(1+.34*sin(pi*t))
    shell((.04*sin(t*4),-.52+t*.91,.16+.11*sin(t*pi)),(w,.145,.12+.06*sin(pi*t)),'Coal',-.12+.16*t)
    for side in (-1,1):
        shell((side*w*.57+.04*sin(t*4),-.51+t*.91,.24+.12*sin(pi*t)),(.086,.115,.042),'BlackChrome',-.28+.15*t,12,6)
for i in range(355):
    u=r.uniform(-1,1);a=r.random()*2*pi;rr=max(0.,1-u*u)**.53
    x=.218*rr*cos(a)+.026*sin(2*u);y=u*.54;z=.16+.10*(1-u*u)+.154*rr*sin(a)
    sc=r.uniform(.007,.020);shell((x,y,z),(sc*.90,sc*1.7,sc*.72),r.choice(['Iron','BlackChrome','Oxide']),r.uniform(-.4,.45),7,4)
for side in (-1,1):
 for k in range(6):
    y=-.36+k*.128;reach=.39+.17*sin(k*.64+.4)**2
    path=[(side*.14,y,.20),(side*.26,y+.037,.25),(side*(reach-.085),y+.072,.27),(side*reach,y-.040,.135),(side*(reach+.062),y-.161,.035),(side*(reach+.106),y-.205,.018)]
    g.tube(path,[.027,.021,.016,.011,.007,.002],'BlackChrome',10)
    for i in (1,2,3):shell(path[i],(.025,.024,.022),'Iron',0,9,5)
    along=[(x*.98,yy+.014,zz-.018) for x,yy,zz in path[0:5]]
    g.tube(along,[.009,.008,.006,.004,.002],'Oxide',7)
for k in range(19):
    a=k*2*pi/19
    g.tube([(.08*cos(a),-.51,.19+.055*sin(a)),(.13*cos(a),-.63,.17+.09*sin(a)),(.12*cos(a+.24),-.72,.11+.063*sin(a))],[.015,.009,.002],'Iron',8)
for i in range(65):
    y=r.uniform(-.88,.77);x=r.uniform(-.55,.55);shell((x,y,.052+r.random()*.03),(.009,.018,.006),'BlackChrome',0,7,4)
g.save('SM_NaniteColony')
drip=Mesh();drip.bead((0,0,0),.006,.006,.023,'Flood');drip.save('SM_SumpDrop')

