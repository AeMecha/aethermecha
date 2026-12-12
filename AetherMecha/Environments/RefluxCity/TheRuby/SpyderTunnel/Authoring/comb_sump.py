"""Scatter tapered render fibers along Spyder's own sculpt and measure the coat surface."""
import sys,json
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
home=Path(__file__).resolve().parents[1];out=Path(sys.argv[-1])
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
rig=json.loads((home.parent/'SensualPrime/Source/Chuck_exit_rig.json').read_text())['bones']
names=[n for n in rig if n in arm.data.bones and n.startswith('J_Bip_')]
actual=np.asarray([list(arm.matrix_world@arm.data.bones[n].head_local)+[1] for n in names])
target=np.asarray([rig[n][2][:3] for n in names]);basis=np.linalg.lstsq(actual,target,rcond=None)[0]
assert np.linalg.norm(actual@basis-target,axis=1).max()<.18
rng=np.random.default_rng(51494);K=19;t=np.linspace(0,1,K)[None,:];parts=[];width=[];kind=[]
def unit(x):return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
def add(points,size,group):
    parts.append(points.astype('f'));n=len(points)
    width.append((rng.uniform(.74,1.24,(n,1))*size*(.88+.12*np.sin(np.pi*np.minimum(t/.15,.5)))*(1-.97*t**2.15)).astype('f'));kind.extend([group]*n)
def grid(o,cols):
    return np.array([o.matrix_world@v.co for v in o.data.vertices]).reshape(-1,cols,3)
cap=grid(bpy.data.objects['Chestnut roots'],80)
n=3900;az=rng.random((n,1));phase=az*2*np.pi
s=t*rng.uniform(.88,1.02,(n,1));u=(az-.054*(1-t)+.012*np.sin(t*np.pi+phase))
def sampled(g,s,u):
    y=s*(len(g)-1);i=np.clip(y.astype(int),0,len(g)-2);v=(y-i)[...,None]
    x=u*g.shape[1];j=np.floor(x).astype(int);v2=(x-j)[...,None]
    return ((1-v)*((1-v2)*g[i,j%g.shape[1]]+v2*g[i,(j+1)%g.shape[1]])
            +v*((1-v2)*g[i+1,j%g.shape[1]]+v2*g[i+1,(j+1)%g.shape[1]]))
pc=sampled(cap,s,u);pc+=unit(pc-[0,.006,1.63])*(.0012+.0021*np.sin(t*np.pi))[...,None];add(pc,.033,0)
# Weave across the part so the broad directional locks meet over a soft crown.
n=2400;lr=rng.choice([-1,1],size=(n,1));root=rng.uniform(.025,.17,(n,1))
s=root+(rng.uniform(.48,.77,(n,1))-root)*t
u=(rng.uniform(-.037,.043,(n,1))+lr*(.05+.22*t**1.16)+.024*np.sin(np.pi*t))%1
pc=sampled(cap,s,u);pc+=unit(pc-[0,.006,1.634])*(.003+.009*np.sin(np.pi*t)+rng.uniform(.001,.004,(n,1)))[...,None]
add(pc,.030,2)
for o in sorted(bpy.context.scene.objects,key=lambda obj:obj.name):
    name=o.name
    if name.startswith('Sculpted wave'):n,size,k=180,.040,1
    elif name.startswith('Side parted'):n,size,k=83,.032,2
    elif name.startswith('Swept hairline'):n,size,k=43,.028,2
    elif name.startswith('Temple •'):n,size,k=29,.026,2
    elif name.startswith('Silhouette wisps'):n,size,k=12,.021,1
    elif name.startswith('Fine curling beard'):n,size,k=56,.035,3
    elif name.startswith('Moustache filaments'):n,size,k=35,.032,4
    else:continue
    g=grid(o,8);mid=g.mean(axis=1);wing=(g[:,0]-g[:,4])*.5;outward=(g[:,2]-g[:,6])*.5
    # Scatter across the breadth of the lock with a graduated curl, fine variation
    # at the tip, and staggered lengths. These remain individual Alembic curves.
    lane=rng.uniform(-1.05,1.05,(n,1));phase=rng.uniform(0,2*np.pi,(n,1))
    q=t*rng.uniform(.89,1.065,(n,1))*(len(g)-1);i=np.clip(q.astype(int),0,len(g)-2);frac=(q-i)[...,None]
    lerp=lambda buf:buf[i]*(1-frac)+buf[i+1]*frac
    fan=lerp(wing);outer=lerp(outward);rad=unit(lerp(mid)-[0,.012,1.63]);rad[:,:,2]*=.20
    pc=lerp(mid)+fan*(lane+.12*np.sin(4.5*t+phase)*np.sin(np.pi*t))[...,None]
    pc+=outer*(.18+.9*np.sqrt(np.maximum(0,1-np.clip(lane,-1,1)**2)))[...,None]
    spread=(.009 if k==1 else .0045 if k==3 else .0032)
    pc+=unit(wing[-5])[None,None,:]*(spread*lane*t**2)[...,None]
    pc+=rad*(rng.uniform(.0003,.004,(n,1))*(.12+t**1.5))[...,None]
    if k in (1,3,4):
        # Curl phases belong to individual fibers so the edge reads as hair,
        # rather than a single hard silhouette when the red rim crosses it.
        scale=.0040 if k==3 else .0025 if k==1 else .0018
        env=np.sin(.85*np.pi*t)*np.minimum(1,4*t)
        pc[:,:,0]+=scale*(np.sin(11.3*t+phase)+.36*np.sin(19.6*t+phase*.7))*env
        pc[:,:,1]+=scale*(np.cos(9.8*t+phase)+.29*np.sin(17.1*t+phase))*env
        if k==3:
            pc[:,:,2]+=(.009*lane+.003*np.sin(8*t+phase))*t**1.7
            pc[:,:,0]+=.008*np.sin(phase)*t**1.8
    add(pc,size,k)
# Plant short, irregular chin and jaw coverage into the same facial surface
# that moves with his dialogue. Length grows gradually into the longer beard.
face=bpy.data.objects['Face'];skin=BVHTree.FromPolygons([face.matrix_world@v.co for v in face.data.vertices],[list(p.vertices) for p in face.data.polygons if face.material_slots[p.material_index].name=='Spyder_Face'])
roots=[];lengths=[];n=2900
for i in range(n):
    h=rng.uniform(-1,1);x=h*.088
    upper=1.535+.047*abs(h)**1.7-.006*np.exp(-(h/.29)**2)
    z=upper-rng.uniform(0,.022)
    hit=skin.ray_cast(Vector((x,-.30,z)),Vector((0,1,0)),.45)[0]
    if hit is None:continue
    roots.append([x,hit.y-.0014,z])
    lengths.append(.016+.052*(upper-z)/.022+rng.uniform(-.006,.011))
n=len(roots);origin=np.array(roots);L=np.array(lengths)[:,None]
phase=rng.uniform(-np.pi,np.pi,(n,1));end=t*L;pc=np.tile(origin[:,None,:],(1,K,1))
pc[:,:,0]+=-2.4*origin[:,0,None]*end+.0028*np.sin(9*t+phase)*np.sin(np.pi*t)
pc[:,:,1]-=end*(.32+.13*np.sin(phase))+.0018*np.sin(11*t+phase)*np.sin(np.pi*t)
pc[:,:,2]-=end
add(pc,.032,3)
# Sample the real cut of the jacket, shirt, chest pocket and collar, including their raised edges.
verts=[];polys=[]
for ob in bpy.context.scene.objects:
    if ob.type!='MESH' or not any(x in ob.name.lower() for x in ('jacket','lapel','shirt','collar','chest patch','pocket flap','probe in breast')):continue
    st=len(verts);verts.extend([ob.matrix_world@v.co for v in ob.data.vertices]);polys.extend([[st+i for i in p.vertices] for p in ob.data.polygons])
tree=BVHTree.FromPolygons(verts,polys);gx=np.linspace(-.225,.225,110);gz=np.linspace(1.16,1.529,100);surface=np.full((len(gz),len(gx)),.30)
for j,z in enumerate(gz):
    for i,x in enumerate(gx):
        h=tree.ray_cast(Vector((x,-.65,z)),Vector((0,1,0)),.89)[0]
        if h:surface[j,i]=h.y
# Regrow the facial hair on the skin. The moustache, soul patch, cheek
# transition and chin all have different directions and growth lengths.
points=np.concatenate(parts);widths=np.concatenate(width);kinds=np.array(kind)
rng=np.random.default_rng(6113)
def skin_y(x,z):
    p=skin.ray_cast(Vector((x,-.35,z)),Vector((0,1,0)),.45)[0]
    return p.y if p is not None else None
def cheek_top(h):
    return 1.545+.047*abs(h)**1.72-.012*np.exp(-(h/.38)**4)
for index in np.flatnonzero((kinds==3)|(kinds==4)):
    moustache=kinds[index]==4
    for _ in range(120):
        h=rng.uniform(-1,1);v=rng.random();a=abs(h)
        if moustache:
            x=.043*h
            z=1.553+.0065*(1-a)+v*.0055-.005*a**2
        else:
            x=.087*h
            top=cheek_top(h)+rng.normal(0,.0035)
            bottom=1.504+.025*a**1.5
            z=bottom+(top-bottom)*v
            # Less dense under the lip except for the small central soul patch.
            if a<.40 and z>1.520+.006*np.exp(-(h/.16)**2) and rng.random()<.72: continue
            if v>.68 and rng.random()<((v-.68)/.32)**1.55*.93:continue
        y=skin_y(x,z)
        if y is not None:break
    else:raise ValueError('facial follicle missed the skin')
    u=t[0];side=np.sign(h);phi,psi=rng.uniform(0,2*np.pi,2);root=np.array([x,y-.00045,z])
    if moustache:
        # Individual whiskers grow out and down from the width of the upper lip.
        reach=(.006+.017*np.sqrt(a)+rng.uniform(.0008,.007))*(.75+.25*v)
        dx=side*reach*u;dz=-(.003+.0065*a+rng.uniform(0,.004))*u**1.18
        xx=x+dx;zz=z+dz
        yy=np.array([skin_y(b,c) for b,c in zip(xx,zz)],dtype=float)
        yy=np.where(np.isfinite(yy),yy,y)-.0010-(.001+rng.uniform(.0004,.0028))*np.sin(.85*np.pi*u)
        points[index]=np.stack([xx,yy,zz],1)
        widths[index]*=rng.uniform(.79,1.10)
    else:
        length=(.163-.034*a**2)*(1.-.52*v**1.7)*rng.uniform(.82,1.20)
        if rng.random()<.19+.32*v**2:length*=rng.uniform(.09,.50)
        if z>1.521 and rng.random()<.7*np.exp(-(x/.018)**2):
            length=min(length,rng.uniform(.023,.074))
        # The profile gains its fullness below the chin. Hairs from the cheeks
        # hang beside it. Stagger the ends to give the beard a soft lower edge.
        swell=np.sin(np.pi*u)
        end_x=x*(.86-.22*length/.19)+rng.normal(0,.011)
        xx=x+(end_x-x)*u**1.7+np.tanh(x/.028)*.005*swell*length/.16
        forward=(.029+.040*(1.-a**1.7))*(length/.16)
        yy=y-.0006-forward*np.sin(np.pi*.68*u)-.009*u
        zz=z-length*u
        env=np.minimum(1.,u*6)*min(1.,length/.06)
        turns=(length/.16)*rng.uniform(2,3.4)*2*np.pi
        amp=rng.uniform(.0018,.0044)
        # Blend coherent bends with the tighter kink of individual fibres.
        xx+=env*(amp*np.sin(turns*u+phi)+.0011*np.sin(29*u+psi))
        yy+=env*(amp*.76*np.cos(turns*u+phi)+.0012*np.sin(26*u+psi))
        zz+=env*.0014*np.sin(turns*u+psi)
        points[index]=np.stack([xx,yy,zz],1)
        widths[index]*=rng.uniform(.61,1.0)
np.savez(out,points=points,width=widths,kind=kinds,basis=basis,gx=gx,gz=gz,front=surface)
print('COMBED',len(kind),'fibers')

