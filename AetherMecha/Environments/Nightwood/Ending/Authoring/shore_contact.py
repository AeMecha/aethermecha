"""Fit the skinned plantar surface to the triangles used by the photographed ground."""
import numpy as np,json
from scipy.spatial.transform import Rotation
from geography import *
from littoral_ground import ys,ds,shore,height
ys=np.asarray(ys);ds=np.asarray(ds);coast=np.array([shore(y) for y in ys])
h=np.array([[height(c+d,y) for d in ds] for y,c in zip(ys,coast)])
def beach(x,y):
 y=-y;j=np.clip(np.searchsorted(ys,y)-1,0,len(ys)-2);b=(y-ys[j])/(ys[j+1]-ys[j])
 d=x-(coast[j]+b*(coast[j+1]-coast[j]));i=np.clip(np.searchsorted(ds,d)-1,0,len(ds)-2)
 a=(d-ds[i])/(ds[i+1]-ds[i]);low=np.minimum(a,b)
 return h[j,i]*(1-np.maximum(a,b))+h[j,i+1]*np.maximum(a-b,0)+h[j+1,i]*np.maximum(b-a,0)+h[j+1,i+1]*low
ref=json.loads((NW/'Source/cast_motion.json').read_text())['target']
verts=json.loads((ROOT/'Source/plantar_weights.json').read_text())
bones=['J_Bip_'+side+'_'+part for side in ['L','R'] for part in ['LowerLeg','Foot','ToeBase']]
pts=np.asarray([p for p,w in verts]);w=np.array([[m.get(k,0) for p,m in verts] for k in bones]);w/=w.sum(axis=0)
poses=np.fromfile(ROOT/'Source/shore_foot_poses.bin','<f4').reshape(N,6,10)
offset=[] 
for k in bones:
 r=ref[k][2];offset.append(Rotation.from_quat(r[3:]).inv().apply(pts-r[:3]))
tracks=[]
for f in range(N):
 if FLOAT<=f<CLIFF:continue
 x,y,z,yaw,*_=body(f);cs=cos(radians(yaw));sn=sin(radians(yaw))
 v=np.zeros_like(pts)
 for j,b in enumerate(poses[f]):
  v+=w[j,:,None]*(Rotation.from_quat(b[3:7]).apply(offset[j]*(b[7:]/100))+b[:3])
 px=x+cs*v[:,0]-sn*v[:,1];py=y+sn*v[:,0]+cs*v[:,1]
 if grove(f):floor=np.full(len(v),GROVE_Z-.5)
 elif CLIFF<=f<RETURN:floor=515+.021*(px-160)+.015*(py-3110)+2.5*np.sin(px*.014+py*.009)
 else:floor=beach(px,py)
 gap=v[:,2]+z-floor
 feet=[]
 for side in (1,-1):
  sel=side*pts[:,0]>0;g=gap[sel];pad=sel&(gap<g.min()+1.15)
  ww=np.exp(-.83*(gap[pad]-g.min()))
  # Heel strike and toe-off have different pressure centres and occlusion shapes.
  center=np.average(np.array([px[pad],py[pad],floor[pad]]),axis=1,weights=ww)
  heel=v[sel&(pts[:,1]<-3),:2].mean(axis=0);toe=v[sel&(pts[:,1]>7),:2].mean(axis=0)
  angle=yaw+degrees(atan2(heel[0]-toe[0],toe[1]-heel[1]))
  feet.append([*np.round(center[:2],4),round(center[2]+.13,4),round(angle,3),round(g.min(),4)])
 tracks.append([f,feet])
(ROOT/'Source/strand_contacts.json').write_text(json.dumps(tracks,separators=(',',':')))
print('CONTACT',len(tracks),tracks[round(42*24)],tracks[-239])
