"""Bake the split-faced maintenance crawlers in the same contact space as the exchange horde."""
from pathlib import Path
import sys, math
import numpy as np
import bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from relief_refuge_vrm import Model,xyz
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi
from relief_pale_osteology import BODY_SCALE,HEAD_SCALE,bone_parts,wisps,fangs
import random
source=here/'pursuit_caches.py'
env={'__file__':str(source)}
exec(source.read_text().split("for surface in ('Hide'")[0],env)
env['src']=here.parent/'Source/Relief'
out=env['src'];abc=env['abc'];limbs=env['limbs'];unit=env['unit'];align=env['align'];parts=env['parts']
skull,tri=parts['Marrow','Skull']
tree=BVHTree.FromPolygons(skull.tolist(),tri,all_triangles=True)
origin=np.array([-9.,49.,113.])
groups={}
def mesh(layer,v,ff,region):
    groups.setdefault(layer,[]).append((np.asarray(v,float),list(ff),region))
def tube(points,radii,layer,region,n=7):
    p=np.array(points);a=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0);a[0]=p[1]-p[0];a[-1]=p[-1]-p[-2]
    a/=np.maximum(1e-8,np.linalg.norm(a,axis=1)[:,None])
    side=np.cross(a,[0.,1.,0.]);side/=np.maximum(1e-8,np.linalg.norm(side,axis=1)[:,None]);orth=np.cross(a,side)
    v=[c+r*(s*math.cos(2*pi*j/n)+o*math.sin(2*pi*j/n)) for c,r,s,o in zip(p,radii,side,orth) for j in range(n)]
    ff=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(p)-1) for j in range(n)]
    mesh(layer,v,ff,region)
def skinpoint(x,z):
    hit=tree.ray_cast(Vector((x-9,98,z+113)),Vector((0,-1,0)),100)[0]
    return hit.y if hit else 58.
# The intact facial planes are a separate UV-mapped animated layer.
model=Model('Sample3')
# At the break, porcelain gives way to thin, branching oxidized seams.
for j in range(5):
    z=np.linspace(1.+4.8*j,4.+4.8*j,14)
    x=2.9+.3*j+.9*np.sin(z*1.2)+.42*np.cos(z*2.17+j)
    y=np.array([skinpoint(a,b) for a,b in zip(x,z)])+.2
    tube(np.c_[x-9,y,z+113],.06+.17*np.sin(np.linspace(0,pi,len(z))),'Porcelain','head',6)
for (category,region),(v,face) in parts.items():
    used,ix=np.unique(np.asarray(face),return_inverse=True)
    vv=v[used];ff=ix.reshape(-1,3);layer=category
    if region=='Skull' and category=='Eyes':
        tri_side=vv[ff][:,:,0].mean(axis=1)<-9
        keep=ff[tri_side];cent=vv[keep].mean(1)
        middle=np.mean(vv[np.unique(keep)],axis=0)
        rr=np.sqrt(((cent[:,0]-middle[0])/.92)**2+(cent[:,2]-middle[2])**2)
        mesh('Eye',vv,keep[rr>.83],'head')
        mesh('DarkIris',vv,keep[rr<=.83],'head')
        continue
    if region=='Husk':
        # Preserve the claws and sparse dark connective tissues around the new bones.
        # Omit the bulky deltoids, old thorax and shoulders from the horde sculpt.
        centers=vv[ff].mean(1);x,y,z=centers.T
        extremities=(z<20)|((abs(x)>44)&(z<45)&(y>35))
        keep=extremities if category!='Alloy' else extremities|((abs(x)>27)&(z<82))
        ff=ff[keep]
        if len(ff):
            uids,ids=np.unique(ff,return_inverse=True)
            mesh(layer,vv[uids],ids.reshape(-1,3),'body')
bone_parts(mesh,tube,limbs,align)
# Loose frost-white locks, swept off the broken side of the face. Each lock
# follows the cranium while its fine ends lag independently behind the crawl.
rng=random.Random(491)
for j in range(218):
    theta=rng.uniform(-pi,pi); phi=rng.uniform(.10,1.28)
    if math.sin(theta)>.36:phi*=.34
    t=np.linspace(0,1,22);g=theta-(.61+.41*math.sin(theta+.5))*t
    a=phi+t*(1.75-phi);cr=np.c_[16.95*np.sin(a)*np.cos(g),-2+15.65*np.sin(a)*np.sin(g),15.8+22.1*np.cos(a)]
    tail=np.maximum(0,(t-.32)/.68);length=rng.uniform(22.,48.)
    forward=np.maximum(0,np.sin(g))
    cr[:,0]+=np.cos(g)*((1.1+4.1*tail)*np.sin(t*(6.5+j%3)+j*.15)+3.4*tail)
    cr[:,1]-=tail**1.5*(11.+13.*forward);cr[:,2]-=length*tail**1.42
    cr[:,0]+=np.sign(np.cos(g))*2.25*tail*np.sin(7*t+j*.41)
    cr[:,1]+=1.7*tail*np.sin(t*11+j)
    width=rng.uniform(.17,.70)*np.sin(.3+2.8*t)**.53*(1-.93*t**3)
    tube(cr+origin,width,'Fibres','hair',5)
# Broad, layered locks break the cranium outline on the intact side. Fine
# fibres split off the ends of each lock and lag through the shoulder stroke.
for j in range(58):
    strand=np.linspace(0,1,29);side=-1 if j<43 else 1
    fan=(j%43)/43.;jitter=rng.uniform(-1.4,1.4)
    reach=rng.uniform(31.,48.) if side<0 else rng.uniform(18.,34.)
    root=np.array([side*(1.+8.*fan),-3.+9.*fan,35.-4.3*fan])
    temple=np.array([side*(18.+4*fan),4.+9*fan,21.+jitter])
    end=np.array([side*(21.+11*fan),-13.+13.*fan,5.-reach])
    p=(1-strand[:,None])**2*root+2*(1-strand[:,None])*strand[:,None]*temple+strand[:,None]**2*end
    p[:,0]+=side*3.*np.sin(pi*strand)+1.4*np.sin(10*strand+j*.14)*strand
    p[:,1]+=np.sin(strand*9+j*.3)*2.*strand
    tube(p+origin,(1.-.975*strand**1.4)*(.49+1.07*np.sin(pi*strand)**.68),'Fibres','hair',6)
wisps(tube)
def pose(v,phase,region):
    angle=2*pi*phase;sin=np.sin;cos=np.cos
    shift=np.array([1.1*sin(angle),.55*cos(2*angle),.78*cos(angle*2+.36)])
    # Lower the hips and shoulders together while the jaw floats clear of the floor.
    base=lambda a: a*BODY_SCALE
    if region!='body':
        q=(v-origin)*HEAD_SCALE
        if region=='hair':
            lag=np.clip((146.-v[:,2])/56.,0,1)**1.8
            q[:,0]+=lag*(3.0*sin(angle-1.0+v[:,2]*.042)+1.1*cos(2*angle+v[:,0]*.16))
            q[:,1]+=lag*(3.7*cos(angle-.6+v[:,0]*.09))
        pitch=.067*sin(angle*2-.62);c,s=cos(pitch),sin(pitch)
        q=q@np.array([[1,0,0],[0,c,s],[0,-s,c]])
        if region=='jaw':q+=np.array([0,.065,-.44])*(.5+.5*sin(angle*2+.28))
        return base(origin)+q+shift*.84
    scaled=base(v)
    def dist(a,b):
        d=b-a;k=np.clip((v-a)@d/(d@d),0,1);return np.sum((v-a-k[:,None]*d)**2,axis=1)
    tr=[scaled+shift];ds=[np.minimum(dist(np.array([-4,-24,52]),np.array([-4,8,87])),dist(np.array([-4,8,87]),origin))*.71]
    for j,(name,(a,b,c),_) in enumerate(limbs):
        q=(phase+[.03,.55,.74,.23][j])%1.;stance=.67;length=151.*16/24*stance; swing=max(0.,(q-stance)/(1.-stance))
        aft=length*(.5-q/stance) if q<=stance else length*(-.5+swing*swing*(3-2*swing))
        aa=base(a)+shift;bb=base(b);cc=base(c)
        target=cc+np.array([2.*sin(pi*swing),aft,(16 if j<2 else 12)*sin(pi*swing)**1.5])
        axis=unit(target-aa);l=np.linalg.norm(base(b)-base(a));m=np.linalg.norm(base(c)-bb)
        d=np.clip(np.linalg.norm(target-aa),abs(l-m)+.1,l+m-.12);along=(l*l-m*m+d*d)/(2*d)
        pole=bb-base(a);mid=aa+axis*along+unit(pole-axis*(pole@axis))*math.sqrt(max(.01,l*l-along*along));end=aa+axis*d
        for orig0,orig1,now,then in [(a,b,aa,mid),(b,c,mid,end)]:
            tr.append(base(v-orig0)@align(base(orig1-orig0),then-now).T+now);ds.append(dist(orig0,orig1))
        tr.append(base(v-c)+end);ds.append(dist(c,c+[0,20,-7])*.8)
    ds=np.stack(ds);wt=np.exp(-np.clip((ds-ds.min(0))/(2*8.8**2),0,60));wt/=wt.sum(0)
    return np.einsum('iv,ivj->vj',wt,np.stack(tr))
from relief_pale_portrait import portrait,export
v,faces,uv=portrait(model,xyz)
export(out,v,faces,uv,[pose(v,i/16,'head') for i in range(17)])
for layer,items in groups.items():
    ff=[];off=0;fr=[[] for _ in range(17)]
    for v,polys,region in items:
        if not len(polys):continue
        ff.extend(tuple(off+i for i in face) for face in polys);off+=len(v)
        for i in range(17):fr[i].append(pose(v,i/16,region))
    abc('GC_Pale_'+layer,[np.concatenate(samples) for samples in fr],ff)
    # A local-space headpiece for the already articulated subject at the observation port.
    if layer in ('Fibres','Porcelain','Eye','DarkIris','Cranium','Mandible','Dentition','Axial','Tissue'):
        headverts=[];headfaces=[];off=0
        for v,faces,region in items:
            if not len(faces):continue
            loc=((v-origin)*(BODY_SCALE if region=='body' else HEAD_SCALE))*[.01,-.01,.01];headverts.extend(loc);headfaces.extend(tuple(off+i for i in reversed(face)) for face in faces);off+=len(v)
        name='SM_Pale_'+layer;d=bpy.data.meshes.new(name);d.from_pydata(headverts,[],headfaces);d.update()
        obj=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(obj);d.materials.append(bpy.data.materials.new(name))
        for f in d.polygons:f.use_smooth=True
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
        bpy.data.objects.remove(obj,do_unlink=True)
# The same moving silver geometry is used at the rail and behind the grille.
fang_frames=[];grille_frames=[]
for i in range(17):
    phase=i/16.
    groups['FluidCanines']=[]
    def add_fang(pts,rs,sides):tube(pts,rs,'FluidCanines','fang',sides)
    fangs(phase,add_fang)
    joint=[];grille=[];off=0;polys=[]
    for v,ff,_ in groups['FluidCanines']:
        joint.append(pose(origin+v/HEAD_SCALE,phase,'head'));grille.append(v)
        polys.extend(tuple(k+off for k in face) for face in ff);off+=len(v)
    fang_frames.append(np.concatenate(joint));grille_frames.append(np.concatenate(grille))
abc('GC_Pale_FluidCanines',fang_frames,polys)
abc('GC_Pale_GrilleCanines',grille_frames,polys)
print('CRAWLER CACHE COMPLETE')

