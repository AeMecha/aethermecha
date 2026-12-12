import numpy as np
from scipy.spatial.transform import Rotation
from pathlib import Path
from scipy.ndimage import gaussian_filter,distance_transform_edt
import os
D=Path(os.environ['DRAPE_WORK'])
r=np.load(D/'rig.npz');v=r['v'];tri=r['tri'];names=list(r['names']);ids=r['indices'];wt=r['weights'];poses=r['poses'];frames=r['frames'];bind=r['bind'];hh=names.index('J_Bip_C_Head')
slots=list(r['slots']); keep=np.array([slots[s] in {'LH_Body','LH_Brocade','LH_Leather','LH_Silk','LH_Binding','LH_Bronze','LH_Gem','LH_Silver','LH_PaleGem','LH_Feather'} for s in r['mi']])
use,t=np.unique(tri[keep],return_inverse=True);t=t.reshape(-1,3)
P=v[use];isbone=wt[use];bi=ids[use];groups={}
for k in np.unique(bi[isbone>.00001]):
 i,j=np.where((bi==k)&(isbone>.00001));groups[k]=(i,isbone[i,j,None],Rotation.from_quat(bind[k,3:7]).inv().apply(P[i]-bind[k,:3]))
def points(i):
 pose=poses[i]
 out=np.zeros_like(P)
 for k,(vs,w,offs) in groups.items():
  if not pose[k,9]:continue
  pp=pose[k]
  out[vs]+=w*(Rotation.from_quat(pp[3:7]).apply(offs*pp[7:]/bind[k,7:])+pp[:3])
 head=pose[hh]
 return Rotation.from_quat(bind[hh,3:7])*Rotation.from_quat(head[3:7]).inv(),out,head
def headspace(i):
 rot,out,head=points(i)
 return rot.apply(out-head[:3])+bind[hh,:3]
from scipy.ndimage import binary_fill_holes,binary_closing
import ctypes,sys
lib=ctypes.CDLL(str(D/'occ.so'));ptr=ctypes.c_void_p
lib.raster.argtypes=[ptr,ptr,ptr,ctypes.c_int,ptr]
target=Path(__file__).resolve().parents[1]/'Source'
pred=np.array([1 if n.startswith('J_Bip_L_') and not any(k in n for k in ['Leg','Foot','Toe','Shoulder']) else 2 if n.startswith('J_Bip_R_') and not any(k in n for k in ['Leg','Foot','Toe','Shoulder']) else 0 for n in names])
vg=pred[bi[np.arange(len(P)),isbone.argmax(1)]]
group=np.where((vg[t]==1).sum(1)>=2,1,np.where((vg[t]==2).sum(1)>=2,2,0)).astype('u1')
# Leave the head/fringe to the existing facial clearance, and discard remote triangles below the skirt.
cut=(P[t,2].min(1)<139)&(P[t,2].max(1)>39)
tc=np.ascontiguousarray(t[cut],dtype='i4');gc=np.ascontiguousarray(group[cut])
def volume(ff):
 raw=np.zeros((113,133,117),dtype='u1')
 for f in ff:
  pts=np.asarray(headspace(np.argmin(abs(frames-f))),dtype='f4',order='C')
  lib.raster(pts.ctypes.data,tc.ctypes.data,gc.ctypes.data,len(tc),raw.ctypes.data)
 shell=binary_fill_holes(binary_closing(raw,iterations=1))
 # Use continuous Euclidean distance in centimeters. A small safety margin covers the sub-voxel triangles.
 sd=(distance_transform_edt(~shell)-distance_transform_edt(shell)).astype('f4')
 sd=gaussian_filter(sd,.62)
 return sd
if __name__=='__main__':
 kind=sys.argv[1]
 if kind=='Glade': ff=np.r_[np.arange(0,427,6),np.arange(1727,2252,6)]
 elif kind=='Walk': ff=np.r_[np.arange(427,1727,12),np.arange(2252,3386,12),np.arange(7033,8476,12)]
 elif kind=='Water': ff=np.arange(3386,5209,9)
 elif kind=='Cliff': ff=np.r_[np.arange(5209,6096,9),np.arange(6386,7033,9)]
 else: ff=None
 path=target/('Drape'+kind+'.sdf')
 with path.open('wb') as out:
  if ff is not None:sets=[ff]
  else:sets=[np.clip(f+np.array([-3,0,3]),6096,6385) for f in range(6096,6389,6)]
  np.array([len(sets)],'<i4').tofile(out)
  for f in sets:
   a=volume(f)
   # Four values per voxel. Interpolate the field and its unit gradient at each strand point.
   dz,dy,dx=np.gradient(a)
   np.stack([a,dx,dy,dz],axis=-1).astype('<f2').tofile(out)
 print(kind,path.stat().st_size,flush=True)
