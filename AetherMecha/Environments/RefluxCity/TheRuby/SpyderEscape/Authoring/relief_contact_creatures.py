"""Two filmed performances from the production Crimstalker topology, in hull-local cm."""
import sys,math,json
from pathlib import Path
import numpy as np
A=Path(__file__).resolve().parent
path=A/'relief_canopy_performance.py'
env={'__file__':str(path)}
exec(path.read_text().split("for category in ('Hide'")[0],env)
globals().update({k:v for k,v in env.items() if k not in ('__file__','__name__')})
field=np.load(D/'UnitOneExterior.npz');X,Z,Y=[field[k] for k in ('x','z','y')]
def front(x,z):
 i=np.clip(np.rint((x-X[0])/.75).astype(int),0,len(X)-1);j=np.clip(np.rint((z-Z[0])/.75).astype(int),0,len(Z)-1)
 return np.nan_to_num(Y[i,j],nan=999.)
anchors=np.array([[-48,264],[18,307],[-43,221],[12,215]],float)
def pins(f):
 a=anchors.copy();a[1]+=np.array([2,-10])*between(f,14,31);a[2]+=np.array([7.,4.])*between(f,40,57)
 return np.c_[a[:,0],front(*a.T)-.24,a[:,1]]
tilt=.23;Q=np.array([[1.,0,0],[0,math.cos(tilt),-math.sin(tilt)],[0,math.sin(tilt),math.cos(tilt)]])
def worldloc(v):return .79*v@Q.T+[-18,-147,208]
def limb_contact(v,w,f):
 load=between(f,4,21)*(1-between(f,32,51));lean=between(f,31,45)*(1-between(f,57,76))
 shift=np.array([2.2*load-3.1*lean,-4.2*load+2*lean,3.8*load+2.5*lean+.55*math.sin(f*.11)])
 out=[worldloc(v+shift)]
 for j,(_, (a,b,c),_) in enumerate(limbs):
  pad=tips[j];anchor=pins(f)[j];pull=(.15+.85*between(f,9+3*j,30+3*j));clench=.27*pull
  pv=v-pad;curl=1-np.cos(np.minimum(1,np.maximum(0,(v[:,1]-c[1])/19))*clench)
  dt=np.array([0,1.,-.25]);clawed=pv+curl[:,None]*dt*16
  palm=anchor+(.79*(clawed@Q.T))
  end=anchor+.79*(c-pad)@Q.T;start=worldloc(a+shift);ab=.79*np.linalg.norm(b-a);bc=.79*np.linalg.norm(c-b);d=unit(end-start);h=np.linalg.norm(end-start)
  along=np.clip((h*h+ab*ab-bc*bc)/(2*max(h,.01)),.05*ab,.995*ab)
  pole=worldloc(b+shift)-start;pole=unit(pole-d*np.dot(d,pole));joint=start+d*along+pole*np.sqrt(max(.001,ab*ab-along*along))
  def segment(v,a,b,p,q):
   old=.79*(v-a)@Q.T;base=.79*(b-a)@Q.T;axis=unit(base);along=old@axis
   return p+(old+along[:,None]*axis*(np.linalg.norm(q-p)/np.linalg.norm(base)-1))@align(base,q-p).T
  out += [segment(v,a,b,start,joint),segment(v,b,c,joint,end),palm]
 res=np.einsum('ij,ijk->jk',w,np.stack(out))
 # Enforce the exact contact point on the actual changing skin, also across material seams.
 for j,pad in enumerate(tips):
  dist=np.sum((v-pad)**2,1);rr=np.exp(-dist/(2*12**2))
  res+=rr[:,None]*deltas[f][j]
 return res
tips=[]
for j,(_,(_,_,c),_) in enumerate(limbs):
 dv=vertices-c;near=vertices[(np.linalg.norm(dv,axis=1)<34)&(dv[:,1]>-1)]
 tips.append(near[np.argmax(near[:,1]-.12*np.abs(near[:,0]-c[0]))])
tips=np.array(tips);deltas=np.zeros((79,4,3))
for f in range(79):
 blend=np.exp(-np.sum((tips[:,None]-tips[None,:])**2,axis=2)/(2*12**2))
 deltas[f]=np.linalg.solve(blend,pins(f)-limb_contact(tips,weights(tips),f))
 assert np.max(abs(limb_contact(tips,weights(tips),f)-pins(f)))<.001
def curled(v,f,part):
 rise=between(f,20,70);stir=between(f,10,18)*(1-between(f,20,31));p=v.copy()
 # Let a wrist twitch and a forelimb gather before the animal rolls off its flank.
 for j,(_,(_,_,paw),_) in enumerate(limbs):
  grip=np.exp(-np.sum((v-paw)**2,axis=1)/(2*25**2));plant=between(f,18+j*4,48+j*3)*(1-between(f,56,73))
  p+=grip[:,None]*np.array([(-1 if j%2 else 1)*8*plant,8*plant+(3*stir if j==0 else 0),7*plant])
 if part=='Jaw':p[:,2]-=2.2*between(f,42,63)
 a=np.deg2rad(76*(1-rise));c,s=np.cos(a),np.sin(a);p=(p-[0,0,60])@np.array([[c,0,-s],[0,1,0],[s,0,c]])+[0,0,60]
 p[:,0]-=31*(1-rise);return p
floors=[curled(vertices,f,'Husk')[:,2].min() for f in range(74)]
def recover(v,f,part):
 p=curled(v,f,part);p[:,2]+=.85-floors[f];return p
# Resolve grazing triangles against the exact production hull, including the lip
# between two samples of the height field. Weld material seams before correction.
import bpy
from mathutils.bvhtree import BVHTree as Tree
bpy.ops.import_scene.fbx(filepath=str(D/'SM_Line_SealedHull.fbx'))
hull=next(o for o in bpy.context.selected_objects if o.type=='MESH')
hv=[tuple(np.array(hull.matrix_world@p.co)*[100,-100,100]) for p in hull.data.vertices]
hface=[tuple(t.vertices) for t in hull.data.polygons];solid=Tree.FromPolygons(hv,hface)
def resolve(batches):
 indices=[];shift=0
 for clips,faces in batches.values():
  indices.extend(tuple(i+shift for i in face) for face in faces);shift+=len(clips[0])
 for f in range(79):
  pts=np.concatenate([clips[f] for clips,_ in batches.values()])
  _,idx,inv=np.unique(np.round(pts,4),axis=0,return_index=True,return_inverse=True)
  v=pts[idx].copy();fs=[tuple(inv[list(t)]) for t in indices]
  candidates=[t for t in fs if np.max(v[list(t),1])>-122]
  hold=np.min(np.linalg.norm(v[:,None]-pins(f)[None,:],axis=2),axis=1)
  for it in range(180):
   tree=Tree.FromPolygons(v,candidates);touch=tree.overlap(solid)
   if not touch:break
   if it==0:active=[candidates[k] for k in set(k for k,_ in touch)]
   ids=np.unique([i for k in set(k for k,_ in touch) for i in candidates[k]])
   v[ids,1]-=np.where(hold[ids]<.5,.065,.42 if it<8 else .90)
   # Test only faces incident on moved vertices, retaining neighbors as the surface relaxes.
   changed=set(ids.tolist());candidates=[t for t in fs if not changed.isdisjoint(t)]
  else:raise RuntimeError(('hull contact failed',f,len(touch)))
  if Tree.FromPolygons(v,fs).overlap(solid):raise RuntimeError(('unresolved exterior',f))
  fixed=v[inv];offset=0
  for clips,_ in batches.values():
   n=len(clips[f]);clips[f]=fixed[offset:offset+n];offset+=n
  if f%12==0:print('exterior verified',f,it,np.min(np.linalg.norm(fixed[:,None]-pins(f)[None,:],axis=2),axis=0),flush=True)
for take,n in [('Purchase',79),('Recovery',74)]:
 import os
 if os.getenv('RAIL_CONTACT_TAKE',take)!=take:continue
 batches={}
 for cat in ('Hide','Marrow','Alloy','Eyes','Feelers'):
  clips=[[] for _ in range(n)];polys=[];off=0
  chunks=[]
  for (k,part),(full,fs) in parts.items():
   if k!=cat:continue
   ids=sorted({i for face in fs for i in face});m={j:i+off for i,j in enumerate(ids)};off+=len(ids);polys.extend(tuple(m[k] for k in p) for p in fs);chunks.append((part,full[ids]))
  if cat=='Feelers':
   for j in range(4):
    p,r,_=form(j,660);chunks.append(('Blade',tube(p,r,16)+[-9,49,113]))
   polys=blade_faces(39,16)
  for part,v in chunks:
   wt=weights(v) if part=='Husk' else None
   for f in range(n):
    if take=='Recovery':pos=recover(v,f,part)
    else:
     if wt is not None:pos=limb_contact(v,wt,f)
     else:
      pulse=between(f,6,21)*(1-between(f,33,55))
      pos=worldloc(v+np.array([2*pulse,2*math.sin(f*.07)-4*pulse,2.6*pulse+(1.3*math.sin(f*.11) if part=='Jaw' else 0)]))
     pos[:,1]=np.minimum(pos[:,1],front(pos[:,0],pos[:,2])-.22)
    clips[f].append(pos)
  batches[cat]=([np.concatenate(c) for c in clips],polys)
 if take=='Purchase':resolve(batches)
 for cat,(clips,faces) in batches.items():abc('GC_Rail_'+take+cat,clips,faces,step=1)
 print('CONTACT TAKE',take,n,flush=True)
