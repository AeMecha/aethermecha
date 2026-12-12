"""Scalp-fitted ash hair and individual metal dental caps for the exchange revenants."""
from pathlib import Path
import sys, math
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from relief_revenant_pose import HEAD,transform,motion
from relief_revenant_gaits import pose
from relief_revenant_eyes import skull_profile
from relief_revenant_face import face
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
rng=np.random.default_rng(198)
bones=np.load(source/'PaleOsteology/Bones.npz')
def cranial(v):
    x,y,z=v.T
    return skull_profile(np.c_[(x+.72)*.101*(1.-.105*np.clip((1510-z)/75,0,1)),(-y-93)*.104,(z-1529)*.105+5.6])
surface_points=[face()[0]-HEAD]
for key in bones:
    if key.endswith('_v') and any(n in key for n in ('parietal_bone','frontal_bone','temporal_bone','occipital_bone')):
        surface_points.append(cranial(bones[key]))
# A depth map of the actual head keeps the forelock outside both the VRoid forehead and the frontal bone.
center=np.array([0.,-.55,7.0])
sk=np.vstack(surface_points)-center
dist=np.linalg.norm(sk,axis=1)
def angles(s):
    return np.arctan2(s[:,1],s[:,0]),np.arctan2(s[:,2],np.hypot(s[:,0],s[:,1]))
theta,elev=angles(sk)
def grid_idx(t,e):
    return ((t+np.pi)*(90/(2*np.pi)))%90,np.clip((e+np.pi/2)*47/np.pi,0,47)
i,j=grid_idx(theta,elev)
field=np.zeros((90,48))
np.maximum.at(field,(i.astype(int),j.astype(int)),dist)
for step in range(5):
    nbr=np.stack([np.roll(field,x,axis=0)[:,np.clip(np.arange(48)+y,0,47)] for x in (-1,0,1) for y in (-1,0,1)])
    fill=nbr.sum(0)/np.maximum((nbr>0).sum(0),1)
    field=np.where(field>0,field,fill)
field=np.maximum(field,6.)
for _ in range(3):
    field=(4*field+np.roll(field,1,0)+np.roll(field,-1,0)+field[:,np.clip(np.arange(48)+1,0,47)]+field[:,np.clip(np.arange(48)-1,0,47)])/8.
def shell(normals,offset):
    i,j=grid_idx(*angles(normals))
    x=i.astype(int);y=j.astype(int);nx=(x+1)%90;ny=np.minimum(47,y+1);u=i-x;v=j-y
    radius=(1-v)*((1-u)*field[x,y]+u*field[nx,y])+v*((1-u)*field[x,ny]+u*field[nx,ny])
    return center+normals*(radius+offset)[:,None]
def unit(x):return x/np.maximum(1.e-8,np.linalg.norm(x,axis=-1,keepdims=True))
points={};faces={};groups={}
def add(part,group,p,idx):
    verts=points.setdefault(part,[]);base=sum(map(len,verts))
    verts.append(p);groups.setdefault(part,[]).append(group)
    faces.setdefault(part,[]).extend(tuple(base+i for i in face) for face in idx)
t=np.linspace(0.,1.,27)
def ribbon(normals,width,elevation,part):
    path=shell(normals,elevation)
    across=unit(np.cross(unit(np.gradient(path,axis=0)),normals))
    v=[]
    for h in np.linspace(-1.,1.,7):
        crest=(1.-h*h)*(.032+.08*width)+.035*np.cos((h*3.+t*.18)*np.pi)*width
        v.append(path+across*(h*width)[:,None]+normals*crest[:,None])
    v=np.stack(v,axis=1).reshape(-1,3)
    add(part,'hair',v,[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(len(t)-1) for j in range(6)])
# Each strip starts at a short offset part, falls down the dome and feathers
# outward at the temple. The frontal fringe follows the same direction as
# the older long side locks. Alternate tip lengths leave an irregular margin.
for j in range(290):
    az=math.tau*(j+.5)/290+rng.uniform(-.007,.007)
    front=np.sin(az)
    front_weight=max(0.,front)
    dx,dy=np.cos(az),np.sin(az)
    part_z=.965
    rise=(.23+.30*dy)
    root=unit(np.array([[.22+.015*np.sin(az*5.),rise,part_z]]))[0]
    stop=1.83-.65*front_weight**3+.065*np.sin(3*az+.7)+rng.uniform(-.09,.09)
    end_az=az-.27*front_weight
    dest=np.array([np.sin(stop)*np.cos(end_az),np.sin(stop)*np.sin(end_az),np.cos(stop)])
    arc=np.arccos(np.clip(np.dot(root,dest),-1,1))
    n=(np.sin((1-t)*arc)[:,None]*root+np.sin(t*arc)[:,None]*dest)/np.sin(arc)
    # Sweep across the human forehead, then separate into fine wisps.
    twist=(.14+.14*front_weight)*np.sin(np.pi*t)+.017*np.sin(t*8+az*5)*t*t
    xx=n[:,0].copy();yy=n[:,1].copy()
    n[:,0]=xx*np.cos(twist)-yy*np.sin(twist)
    n[:,1]=xx*np.sin(twist)+yy*np.cos(twist)
    depth=.46+.11*np.sin(az*7)+.17*np.sin(np.pi*t)+.04*np.sin(az*19.5+t*2)
    width=rng.uniform(.15,.255)*(.30+.79*np.sin(.32+t*2.25))*(1.-.995*t**3)
    ribbon(n,width,depth,'Mantle' if j%5==2 else 'Parting')
    if j%3==1:
        # Feathered filaments follow their host lock with a slightly lifted tip.
        bias=.005*np.sin(np.pi*t*2+az)*t+.007
        fine=n.copy();fine[:,0]+=bias
        ribbon(unit(fine),width*.22,depth+.11+.17*t**3,'Mantle')

# Dress selected anatomical crowns, tapering their visible edge just past the enamel.
for side in ('left','right'):
    for row,which in [('upper','secondary_canine'),('upper','lateral_secondary_incisor'),('upper','central_secondary_incisor'),('lower','secondary_canine'),('lower','central_secondary_incisor')]:
        v=cranial(bones[side+'_'+row+'_'+which+'_tooth_v'])
        upper=row=='upper'
        pivot=v.mean(axis=0)
        pivot[2]=np.percentile(v[:,2],88 if upper else 12)
        v=pivot+(v-pivot)*[.88,.85,.73]
        edge=np.percentile(v[:,2],9 if upper else 91)
        tip=v[abs(v[:,2]-edge)<.19].mean(0)
        x=tip[0];y=np.percentile(v[:,1],95)+.055
        sign=-1 if upper else 1
        long='canine' in which
        root=edge-sign*(.66 if long else .41)
        length=1.85 if long else 1.1
        width=np.ptp(v[:,0])*(.51 if long else .48)
        levels=[(0.,.78),(.13,1.),(.46,.88),(.72,.56),(1.,.028)]
        grid=[]
        for h,size in levels:
            for az in np.arange(12)*math.tau/12:
                grid.append([x+width*size*math.cos(az)+(.15 if side=='left' else -.15)*h*h,
                             y-.34+.37*size*math.sin(az)+.10*math.sin(h*math.pi),
                             root+sign*length*h])
        idx=strip(len(levels),12)
        add('CutSteel','head' if upper else 'jaw',np.array(grid),idx)

for part in points:
    count=96 if part!='CutSteel' else 30
    for label,cycle,crawling in [('Grille',count,None),('Walk',30,False),('Crawl',30,True)]:
        if crawling and part!='CutSteel':continue
        frames=[]
        for f in range(cycle+1):
            ph=f/cycle;trs=pose(ph,bool(crawling))
            verts=[]
            for v,joint in zip(points[part],groups[part]):
                if crawling is None:
                    if joint=='jaw':
                        neutral=motion(.18);h0,h1,hr=neutral['head']
                        v=(transform(v+HEAD,joint,neutral,.18)-h1)@hr
                    elif joint=='hair':
                        v=v.copy();lag=np.clip((16.-v[:,2])/13.,0,1)**2
                        v[:,0]+=.17*lag*np.sin(math.tau*ph+v[:,2]*.16)
                        v[:,1]+=.09*lag*np.sin(math.tau*ph+v[:,0]*.21)
                else:v=transform(v+HEAD,joint,trs,ph)
                verts.append(v)
            frames.append(np.concatenate(verts))
        assert np.allclose(frames[0],frames[-1],atol=.00002)
        abc('GC_LockNine_'+label+part,frames,faces[part])
print('CROWN AND DENTAL CACHES COMPLETE')

