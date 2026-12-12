"""Prepare the captured slow walk for the Spyder retarget using c3d and SciPy.

CMU Graphics Lab motion capture database, subject 07, trial 04.
https://mocap.cs.cmu.edu/subjects/07/07_04.c3d
The database was created with funding from NSF EIA-0196217.
"""
from pathlib import Path
import numpy as np, c3d
from scipy.ndimage import gaussian_filter1d
source_dir=Path(__file__).resolve().parents[1]/'Source'
with (source_dir/'CMU_07_04.c3d').open('rb') as source:
    reader=c3d.Reader(source)
    names=[s.strip().split(':')[-1] for s in reader.point_labels]
    frames=np.array([p.copy() for _,p,_ in reader.read_frames()])
def marker(name):
    i=names.index(name)
    assert np.all(frames[:,i,3]>=0),name
    return gaussian_filter1d(frames[:,i,:3].astype(float)/1000,1.8,axis=0)
def unit(a):return a/np.linalg.norm(a)
pelvis=sum(marker(n) for n in ['LFWT','LBWT','RFWT','RBWT'])/4
# Camera volume floor rises slightly along the line of travel. Estimate it from
# the ankle markers during the four flat-foot holds, independently for each boot.
forward=unit((pelvis[350]-pelvis[64])[:2]);left=np.array([-forward[1],forward[0]])
def local(a):return np.stack([a[:,:2]@left,-a[:,:2]@forward,a[:,2]],1)
def sample(v,at):return np.stack([np.interp(at,np.arange(len(v)),x) for x in np.atleast_2d(v.T)],-1)
def cyclic(v,at):
    q=sample(v,at);u=np.linspace(0,1,len(q))[:,None]
    # Match the cycle on its rest value and derivative.
    q-=u*(q[-1]-q[0]);return gaussian_filter1d(q[:-1],2.,mode='wrap',axis=0)
phase=np.linspace(0,1,257);at=np.interp(phase,[0,.5,1],[49,141,225])
data={};pel=local(pelvis)
# Remove only forward drift and the capture floor slope.
for j,k in enumerate(('side','surge','rise')):
    v=cyclic(pel[:,j],at);v-=v.mean(axis=0);data[k]=v[:,0]
for prefix,l,r in [('pel','LFWT','RFWT'),('rib','LSHO','RSHO')]:
    axis=local(marker(l)-marker(r))
    for n,k in [('yaw',1),('roll',2)]:
        v=cyclic(np.degrees(np.arctan2(axis[:,k],axis[:,0])),at);v-=v.mean()
        data[prefix+n]=v[:,0]
for side,first,other,last in [('L',85,173,262),('R',173,262,345)]:
    heel,toe,ank=[marker(side+n) for n in ('HEE','TOE','ANK')]
    x=local(ank)[:,1]*-1;y=local(ank)[:,0]
    frame=np.interp(phase,[0,.5,1],[first,other,last]);pos=sample(x,frame)[:,0]
    q=np.maximum.accumulate(np.clip((pos-pos[0])/(pos[-1]-pos[0]),0,1))
    q=np.clip((q-.003)/.994,0,1)
    for n,val in [('progress',q),('out',sample(y,frame)[:,0]-(y[first]+(y[last]-y[first])*q)),
                  ('lift',sample(ank[:,2],frame)[:,0]-(ank[first,2]+(ank[last,2]-ank[first,2])*q))]:
        data[side+n]=val
    length=np.linalg.norm((toe-heel)[:,:2],axis=1)
    roll=sample(np.degrees(np.arctan2(heel[:,2]-toe[:,2],length)),frame)[:,0]
    data[side+'pitch']=roll-((1-q)*roll[0]+q*roll[-1])
    shoulder,elbow,wrist=[marker(side+n) for n in ('SHO','ELB','WRA')]
    wrist=.5*(wrist+marker(side+'WRB'))
    for label,v in [('upper',elbow-shoulder),('fore',wrist-elbow)]:
        data[side+label]=cyclic(local(v),at)
    k=local(marker(side+'KNE')-.5*(marker(side+'THI')+ank))[:,0]
    data[side+'knee']=cyclic(k,at)[:,0]
np.savez_compressed(source_dir/'SlowWalk_07_04.npz',**data)
for k in ('side','surge','rise','pelroll','pelyaw','ribroll','ribyaw','Lout','Llift','Lpitch'):
 print(k,np.round([data[k].min(),data[k].max()],4))
