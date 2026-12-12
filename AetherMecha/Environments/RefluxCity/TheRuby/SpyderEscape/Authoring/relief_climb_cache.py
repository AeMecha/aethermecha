"""A head-first descent with three loaded claws, individually planted reaches and a continuous landing."""
from pathlib import Path
import sys,numpy as np,math
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
from relief_descent import END,distance,location
lib=a/'pursuit_caches.py';env={'__file__':str(lib)};exec(lib.read_text().split("for surface in ('Hide'")[0],env)
abc,parts,limbs,unit,align,deform=[env[n] for n in ('abc','parts','limbs','unit','align','deform')];env['src']=a.parent/'Source/Relief'
sys.path.insert(0,str(env['orig'].parent/'Authoring'))
from crimstalker_fangs import form,tube,faces as blade_faces
def frame(d):
 p,f,u=map(np.array,location(d));return p,np.stack((np.cross(f,u),f,u),axis=1)
def grip(d,across):
 p,b=frame(d);p=p+b[:,0]*across
 # Each contact adheres to an actual face of the floor/wall corner.
 if d<-21:p[0]=-4
 else:p[2]=4.
 return p
def ease(x):x=np.clip(x,0,1);return x*x*(3.-2*x)
def closest(v,a,b):
 axis=b-a;k=np.clip((v-a)@axis/(axis@axis),0,1);return ((v-a-k[:,None]*axis)**2).sum(axis=1)
def pose(v,f,head=False,jaw=False):
 d=distance(f);o,b=frame(d);phase=d/77.;lean=np.sin(2*np.pi*phase)
 def body(p):
  q=p.copy();q[:,0]=q[:,0]*.91+1.9*lean;q[:,1]=q[:,1]*.89;q[:,2]=q[:,2]*.58+2.1*np.cos(2*np.pi*phase+.2)
  return q@b.T
 if head:
  out=body(v)+b[:,2]*(1.25*lean-(1.3 if jaw else 0))
 else:
  transforms=[body(v)];distances=[np.minimum(closest(v,np.array([-4,-24,52]),np.array([-4,8,87])),closest(v,np.array([-4,8,87]),np.array([-9,49,113])))*.72]
  for j,(name,(p,m,h),_) in enumerate(limbs):
   off=(.01,.52,.76,.26)[j];q=(phase+off)%1
   site=d+(81 if name[1]=='F' else -22)+(.365-q)*77
   lat=(-1 if name[0]=='L' else 1)*(66 if name[1]=='F' else 49)
   A=grip(site,lat);B=grip(site+77,lat);s=np.clip((q-.74)/.26,0,1);reach=ease(s)
   palm=A*(1-reach)+B*reach+b[:,2]*(11*np.sin(np.pi*s)) -o
   shoulder=body(p[None])[0];vdir=unit(palm-shoulder);la=np.linalg.norm(m-p);lb=np.linalg.norm(h-m)
   length=np.clip(np.linalg.norm(palm-shoulder),abs(la-lb)+.015,la+lb-.015)
   along=(la*la-lb*lb+length*length)/(2*length)
   side=-1 if name[0]=='L' else 1
   pole=b@np.array([side*35.,-24.,19.]);pole=unit(pole-vdir*(vdir@pole))
   mid=shoulder+vdir*along+pole*math.sqrt(max(.001,la*la-along*along))
   for start,end,now,then in [(p,m,shoulder,mid),(m,h,mid,palm)]:
    src=end-start;delta=then-now;rot=align(b@src,delta)@b
    transforms.append((v-start)@rot.T+now);distances.append(closest(v,start,end))
   toe=h+[0,20,-7];transforms.append((v-h)@b.T+palm);distances.append(closest(v,h,toe))
  ds=np.stack(distances);wt=np.exp(-np.clip((ds-ds.min(0))/(2*8.2**2),0,55));wt/=wt.sum(0);out=np.einsum('iv,ivj->vj',wt,np.stack(transforms))
 blend=ease((f-END+22)/22)
 if blend>0:out=out*(1-blend)+deform(v,(f-END)/16%1,head,jaw)*blend
 return out
frames=list(range(0,END+1,2))
for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
 batch=[[] for _ in frames];faces=[];base=0
 if layer=='Feelers':
  for j,f in enumerate(frames):
   for k in range(4):
    p,r,_=form(k,656 if k==0 else 780);v=np.linspace(0,1,len(p));p[:,0]+=v*v*3.1*math.sin(f*.10+k);p[:,2]-=v*v*6
    batch[j].append(pose(tube(p,r,16)+[-9,49,113],f,True))
  faces=blade_faces(39,16)
 else:
  for (cat,part),(whole,polys) in parts.items():
   if cat!=layer:continue
   ids=sorted({n for poly in polys for n in poly});idx={n:base+k for k,n in enumerate(ids)};base+=len(ids);v=whole[ids]
   faces.extend(tuple(idx[n] for n in poly) for poly in polys)
   for j,f in enumerate(frames):batch[j].append(pose(v,f,part!='Husk',part=='Jaw'))
 abc('GC_RailClimb_'+layer,[np.concatenate(x) for x in batch],faces,step=2)
print('CLIMB BAKED')

