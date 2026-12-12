"""Four repeatable photographic layers for a Crimstalker vaporizing in the plasma sweep."""
from pathlib import Path
from math import sin,cos,pi
import numpy as np
a=Path(__file__).resolve().parent;lib=a/'pursuit_caches.py';env={'__file__':str(lib)};exec(lib.read_text().split("for surface in ('Hide'")[0],env)
abc=env['abc'];env['src']=a.parent/'Source/Relief';parts=env['parts'];deform=env['deform'];rng=np.random.default_rng(91)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3.-2*x)
def addtube(A,B,C,rs,vs,fs):
 points=np.array([A,B,C]);rings=[];u=None
 for i,p in enumerate(points):
  ax=points[min(i+1,2)]-points[max(0,i-1)];ax/=np.linalg.norm(ax)
  u=np.cross(ax,[0.,1.,0.]) if u is None else u-ax*np.dot(u,ax);u/=max(.001,np.linalg.norm(u));v=np.cross(ax,u)
  ring=[p+rs[i]*(u*cos(j*pi/4)+v*sin(j*pi/4)) for j in range(8)];rings.append(ring)
 o=len(vs);vs.extend(np.concatenate(rings));fs.extend((o+k*8+j,o+k*8+(j+1)%8,o+(k+1)*8+(j+1)%8,o+(k+1)*8+j) for k in range(2) for j in range(8))
def triangles(kind):
 tris=[]
 for (group,part),(v,fs) in parts.items():
  if kind=='Bone' and group!='Marrow':continue
  if kind=='Hull' and group in ('Marrow','Eyes'):continue
  ix=np.array(fs);raw=deform(v,.295,part!='Husk',part=='Jaw');tris.extend(raw[ix])
 if kind=='Bone':
  vs=[];fs=[]
  for _,pts,_ in env['limbs']:
   for u,v in zip(pts,pts[1:]):
    mid=(u+v)*.5
    addtube(u,mid,v,[3.3,1.9,3.0],vs,fs)
    addtube(u+[1.3,0,0],mid+[3.8,0,0],v+[1.1,0,0],[1.1,1.0,1.4],vs,fs)
   toe=pts[-1]
   for j in range(-2,3):addtube(toe,toe+[j*2.8,8,-4],toe+[j*5.,19,-6],[1.5,1.1,.55],vs,fs)
  for j in range(10):
   c=np.array([-4.,-23+j*4,60+j*3.8]);addtube(c+[0,-2,-3],c,c+[0,2,3],[3.5,5.2,3.7],vs,fs)
  for side in (-1,1):
   for j in range(8):
    c=np.array([-4.,9+j*2.,66+j*3.6]);addtube(c+[0,-9,0],c+[side*(17+j*.86),-4,2],c+[side*11,8,-5],[1.6,1.6,.95],vs,fs)
  raw=deform(np.asarray(vs),.295)
  for q in fs:tris.extend((raw[[q[0],q[1],q[2]]],raw[[q[0],q[2],q[3]]]))
 return np.array(tris)
for kind in ('Bone','Hull'):
 tris=triangles(kind);center=tris.mean(axis=1);face=tris-center[:,None]
 cell=np.floor(center/(12 if kind=='Bone' else 9));noise=(np.sin(cell@np.array([4.73,13.01,16.89]))*4171)%1
 born=(-1+(center[:,0]+76)*.040+noise*2 if kind=='Hull' else 10+(center[:,0]+70)*.05+noise*4)
 direction=np.c_[.67+noise*.58,.46*np.sin(cell[:,1]),.42+noise*.57];frames=[]
 for f in range(0,61,2):
  age=np.maximum(f-born,0);d=ease(age/(9. if kind=='Hull' else 13.));travel=age*(.78 if kind=='Hull' else .43)
  pts=center+direction*travel[:,None];pts[:,2]+=age*.51-.023*age**2
  xyz=pts[:,None]+face*(1-d[:,None,None]);frames.append(xyz.reshape(-1,3))
 ix=np.arange(3*len(tris)).reshape(-1,3).tolist();abc('GC_Arc_'+kind,frames,ix,step=2)
for kind,count in [('Embers',460),('Dust',810)]:
 pts=triangles('Hull');centers=pts[rng.integers(0,len(pts),count)].mean(1);born=rng.uniform(0,13,count)+(centers[:,0]+70)*.035
 vel=np.c_[rng.normal(1.6,1.1,count),rng.normal(-.18,.68,count),rng.uniform(.15,2.9,count)]
 size=rng.uniform(.38,1.49,count)*(1 if kind=='Embers' else 1.20);lives=rng.uniform(12,34,count)
 shape=np.array([[0,0,1],[1,0,-.70],[-.5,.84,-.70],[-.5,-.84,-.70]])[None]*size[:,None,None]
 ids=[tuple(4*j+k for k in q) for j in range(count) for q in ((0,1,2),(0,2,3),(0,3,1),(1,3,2))];frames=[]
 for f in range(0,61,2):
  age=np.maximum(f-born,0);x=centers+age[:,None]*vel;x[:,0]+=age*.32*np.sin(centers[:,2]*.13+age*.11);x[:,2]+=-(.034 if kind=='Embers' else .010)*age**2
  gain=ease((f-born)/3)*(1-ease((age-4)/(lives-4)))
  frames.append((x[:,None]+shape*gain[:,None,None]).reshape(-1,3))
 abc('GC_Arc_'+kind,frames,ids,step=2)
print('ARC CACHE COMPLETE')

