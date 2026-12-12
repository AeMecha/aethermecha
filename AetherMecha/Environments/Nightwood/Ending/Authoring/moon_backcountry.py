"""Distant blue mountains and a woodland rising behind the moon meadow."""
import math,random,bpy,sys
from pathlib import Path
from math import sin,cos,exp,pi
from mathutils import Vector,noise
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geography import ROOT,ground
bpy.ops.wm.read_factory_settings(use_empty=True)
def world(u,w):return (435+.891*u-.454*w,4275+.454*u+.891*w)
def terrain(u,w):
    # The nearest ridge is wooded, the next two break into rocky folds. Leave a saddle on axis.
    x,y=world(u,w)
    n=.43*cos(w*.0011+1.26*sin(u*.00069))+.23*cos(w*.0021-u*.00084)+.19*sin(w*.0033+u*.0017)+.15*cos(w*.0053+u*.0021)
    peak= .40+.60*(1-exp(-((w-350)/2750)**2))
    foothill=exp(-((u-5950-420*cos(w*.00044))/1630)**2)*(320+165*n+105*sin(.00069*w))
    first=exp(-((u-9250-870*sin(w*.00037))/1750)**2)*(830+(850+540*n)*peak+360*sin(w*.00091+.8))
    outer=exp(-((u-15400+1150*sin(w*.00048))/2500)**2)*(1050+peak*(1630+910*n)+465*sin(w*.00068-.7))
    # Inclined bands of resistant rock form ribs down the face. Broad mass and fine
    # erosion share a domain so a gully continues down the slope under the trees.
    q=noise.noise_vector(Vector((u*.00040,w*.0004,2.97)))
    pos=Vector((w*.00084+.49*q.y,u*.00105+.71*q.x,2.611))
    crest=(1-abs(noise.noise(pos)))**4
    grit=noise.fractal(pos*3.15,.88,2.07,3)
    erosion=(crest-.485)*410.+grit*126.
    return ground(x,y)-72+foothill+first+outer+min(1.,(first+outer)/980.)*erosion
def export(name,verts,faces,slots,mats,smooth):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x/100,-y/100,z/100) for x,y,z in verts],[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    for m in mats:mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    for p,s in zip(mesh.polygons,slots):p.material_index=s;p.use_smooth=smooth
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
V=[];F=[]
for j in range(173):
    u=2350+j*113
    for k in range(421):
        w=(k-210)*89;x,y=world(u,w);V.append((x,y,terrain(u,w)))
        if j*k:
            i=len(V)-1;F.append((i-422,i-421,i,i-1))
# UE sees the upper face of the two-sided material.
export('SM_MoonMountains',V,F,[0]*len(F),['Striated blue schist'],True)
rng=random.Random(9921);V=[];F=[];slots=[]
for i in range(13100):
    u=rng.uniform(2870,13000);w=rng.uniform(-10100,10100)
    z=terrain(u,w)
    if z>1910+130*sin(w*.0012) or u<3350+620*sin(w*.00083) or (u<4400 and abs(w)<330):continue
    if rng.random()>.76+.21*cos(w*.0032+.86*sin(u*.004)):continue
    x,y=world(u,w);h=rng.uniform(130,330)*(1.14 if u<5400 else .9);radius=h*rng.uniform(.12,.25);angle=rng.random()*2*pi;tilt=rng.uniform(-11,11)
    cl=0 if i%4 else 1
    # Thin asymmetric whorls form a branched silhouette against the rock. Let the
    # longest branches droop, and make the crown narrow as it reaches the leader.
    for lev in range(6):
        low=.12+lev*.122;top=min(1.,low+.32);width=(1.-low)**.76
        height=z+h*low;ids=[];m=5
        for k in range(m):
            a=angle+2*pi*k/m+.92*lev
            rad=width*radius*rng.uniform(.85,1.17)
            for e,dip,reach in [(-.44,.1,.64),(0,-.10,1.),(.34,.06,.69)]:
                ids.append(len(V));V.append((x+tilt*low+reach*rad*cos(a+e),y+reach*rad*sin(a+e),height+h*(dip*.35+rng.uniform(-.015,.015))))
        ti=len(V);V.append((x+tilt*top,y,z+h*top))
        for k in range(len(ids)):
            F.append((ids[(k+1)%len(ids)],ids[k],ti));slots.append(cl)
export('SM_MoonPineRidges',V,F,slots,['Fir','Silver larch'],False)
