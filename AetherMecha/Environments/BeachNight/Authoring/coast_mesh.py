from pathlib import Path
import bpy, sys, math, random
from math import sin,cos,pi
dst=Path(__file__).resolve().parents[1]/'Source'
sys.path.insert(0,str(Path(__file__).parent))
from coast import shore,height
bpy.ops.wm.read_factory_settings(use_empty=True)
def export(name,v,f):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata([(x/100,-y/100,z/100) for x,y,z in v],[],[tuple(reversed(p)) for p in f]); mesh.update()
    ob=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(ob)
    for poly in mesh.polygons: poly.use_smooth=True
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
ys=[-200000,-52000,-21000,-9000]+sorted(set(range(-3600,7001,55))|set(range(-1400,2200,20))|set(range(-48,106,3)))+list(range(7200,20001,200))+[26500,36000,52000,81000,140000,200000]
ds=[-240000,-130000,-80000,-52000,-36500,-25000,-18000,-12000,-8700,-5900,-4200,-3200]+sorted(set(range(-2400,2201,35))|set(range(-1100,455,13))|set(range(298,477,3)))+[2600,3000,3700,4900,6000,8500,13000,31000,70000]
v=[];f=[]
for j,y in enumerate(ys):
    for i,d in enumerate(ds):
        x=shore(y)+d;v.append((x,y,height(x,y)))
        if i and j:
            n=len(v)-1; w=len(ds); f.append((n-w-1,n-w,n,n-1))
export('SM_TidalStrand',v,f)
r=random.Random(1303)
v=[];f=[]
def ribbon(a,b,c,w):
    idx=len(v)
    for p,s in [(a,-1),(a,1),(b,-.58),(b,.58)]:v.append((p[0]+w[0]*s,p[1]+w[1]*s,p[2]+w[2]*s))
    v.append(c); f.extend([(idx,idx+1,idx+3,idx+2),(idx+2,idx+3,idx+4)])
for i in range(3000):
    y=r.uniform(-2300,9300); d=r.uniform(740,2600)
    if r.random()>.52+.25*sin(y*.009+d*.014)+.18*cos(y*.015-d*.02):continue
    x=shore(y)+d
    for j in range(r.randint(12,26)):
        an=r.random()*2*pi; rad=r.random()*13; xx=x+rad*cos(an); yy=y+rad*sin(an);z=height(xx,yy)-1.6
        h=r.uniform(12,48); bend=r.uniform(4,26)
        ribbon((xx,yy,z),(xx+bend*.34*cos(an),yy+bend*.34*sin(an),z+h*.67),(xx+bend*cos(an),yy+bend*sin(an),z+h),(-.7*sin(an),.7*cos(an),0))
export('SM_SeaOats',v,f)
v=[];f=[]
for i in range(700):
    y=r.uniform(-1500,1600);d=r.uniform(70,900);x=shore(y)+d;z=height(x,y)-.08
    w=r.uniform(.25,1.4);n=len(v);ang=r.uniform(0,6)
    for j in range(7):
        a=2*pi*j/7;v.append((x+w*(cos(a)*cos(ang)-.62*sin(a)*sin(ang)),y+w*(cos(a)*sin(ang)+.62*sin(a)*cos(ang)),z))
    v.append((x+.15*w,y,z+w*.29))
    for j in range(7):f.append((n+j,n+(j+1)%7,n+7))
export('SM_ShellFragments',v,f)
# Salt-pruned stands interspersed with the sea oats. Each leaf catches a different face of the light.
v=[];f=[]
for i in range(155):
    cy=r.uniform(-1300,9500);cd=r.uniform(870,1750)
    for cl in range(r.randint(3,10)):
        yy=cy+r.uniform(-77,77);d=cd+r.uniform(-42,42);xx=shore(yy)+d
        zz=height(xx,yy);radius=r.uniform(18,47);h=radius*r.uniform(.56,1.15)
        for j in range(r.randint(36,87)):
            a=r.uniform(0,2*pi);rr=(r.random()**.5)*radius
            x=xx+rr*cos(a);y=yy+rr*sin(a)
            z=zz+h*(max(.05,1-(rr/radius)**2)**.52)*r.uniform(.64,1.0)
            sz=r.uniform(2,6.9);b=a+r.uniform(-1.3,1.3);w=sz*.51;n=len(v)
            v+= [(x-sz*cos(b),y-sz*sin(b),z-1.7),(x+w*sin(b),y-w*cos(b),z+.3),(x+sz*cos(b),y+sz*sin(b),z+2),(x-w*sin(b),y+w*cos(b),z-1),(x,y,z+1.5)]
            f.extend([(n,n+1,n+4),(n+1,n+2,n+4),(n+2,n+3,n+4),(n+3,n,n+4)])
export('SM_SaltScrub',v,f)
