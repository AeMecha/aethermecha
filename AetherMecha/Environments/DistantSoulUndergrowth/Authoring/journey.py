"""Drive Nightwood travel from the donor's extracted stride and solve the boots against the trail."""
from pathlib import Path
import numpy as np,json,gzip,struct
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from scipy.io import wavfile
from scipy.signal import find_peaks
src=Path(__file__).resolve().parents[1]/'Source';sets=src.parents[1];forest=sets/'Nightwood/Source'
tim=json.loads((src/'timing.json').read_text());speed=json.loads((sets/'DistantSoul/Source/speeds.json').read_text())['Lhaeira']
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-8)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def height(x,y):
 X=x/100;Y=-y/100
 return 100*np.clip((np.hypot(X,Y)-2.2)/5,0,1)*(.26*np.sin(.53*X+.27*Y)+.21*np.cos(.48*Y-.17*X)+.09*np.sin(X*1.13-.32*Y))-.5
sr,drum=wavfile.read('/tmp/distant-soul/drums.wav');hop=160
frame=np.lib.stride_tricks.sliding_window_view(drum.astype(np.float32)/32768,1024)[::hop];spec=np.abs(np.fft.rfft(frame*np.hanning(1024),axis=-1))
log=np.log1p(spec*5);impact=sum(w*np.maximum(0,np.diff(log[:,a:b],axis=0,prepend=log[:1,a:b])).mean(1) for a,b,w in [(2,11,.45),(11,102,.35),(102,390,.20)])
peaks,_=find_peaks(impact,distance=10,prominence=np.percentile(impact,64));hits=(peaks*hop+512)/sr
weight=impact[peaks]/np.percentile(impact[peaks],83);strong=weight>.66
(src/'drums.json').write_text(json.dumps(np.c_[hits[strong],np.minimum(weight[strong],2)].round(4).tolist()))
ref=json.loads((forest/'cast_motion.json').read_text())['target']
hulls=json.loads((forest/'boot_contacts.json').read_text())['local_vertices']
with gzip.open(forest/'dance.bin.gz','rb') as f:
 hdr=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));N=hdr['frames'];orig={k:np.frombuffer(f.read(N*28),'<f4').reshape(N,7).copy() for k in hdr['bones']}
t=np.arange(N)/30/speed
def multi(v):return np.broadcast_to(v,(N,len(v))).copy()
def rigrot(k):return R.from_quat(ref[k][2][3:])
beats=np.interp(t,tim['beats'],np.arange(len(tim['beats'])))
stroll=np.zeros(N)
for a,b in [(14.3,23.8),(105.7,118.1),(140.8,155),(174.5,188.4),(204.8,216.7),(261.3,274.1),(289.6,301.1)]:
 stroll+=ease((t-a)/1.55)*ease((b-t)/1.7)
stride=151.;travel=np.cumsum(stroll*np.gradient(beats)*stride/8)
x=55*np.sin(travel/410)+32*np.sin(travel/257);y=travel;yaw=-np.rad2deg(np.arctan(55/410*np.cos(travel/410)+32/257*np.cos(travel/257)))*ease(travel/75)
z=height(x,y)+.5
with gzip.open(sets/'RefluxCity/DreamsTunnel/Source/performance_sources.json.gz','rt') as f:d=json.load(f)['walk']
cap=np.array(d['frames']);cap[:,:,:3]-=np.linspace(0,450,len(cap))[:,None,None]*[0,1,0]
phase=(travel/stride+.19)%1;ii=phase*(len(cap)-1);idx=ii.astype(int);frac=(ii-idx)[:,None,None];a=cap[idx];b=cap[idx+1].copy();b[:,:,3:]*=np.where((a[:,:,3:]*b[:,:,3:]).sum(2)<0,-1,1)[:,:,None];take=a+(b-a)*frac
pos={k:take[:,i,:3] for i,k in enumerate(d['names'])}
def donorrot(k):return R.from_quat(take[:,d['names'].index(k),3:])*R.from_quat(d['reference'][k][3:]).inv()
local={};world={}
def fk(k):
 if k not in world:
  par=ref[k][0]
  if par not in ref:world[k]=(multi(ref[k][2][:3]),R.from_quat(multi(ref[k][2][3:])))
  else:
   pp,pr=fk(par);row=local.get(k,orig.get(k))
   if row is None:row=multi(ref[k][1])
   world[k]=(pp+pr.apply(row[:,:3]*100),pr*R.from_quat(row[:,3:]))
 return world[k]
def setq(k,desired):
 local[k][:,3:]=(fk(ref[k][0])[1].inv()*desired).as_quat();world.pop(k,None)
def direct(k,child,vector):
 parq=fk(ref[k][0])[1]*R.from_quat(ref[k][1][3:]);start=unit(parq.apply(multi(ref[child][1][:3])));end=unit(vector)
 turn=R.from_quat(unit(np.c_[np.cross(start,end),1+(start*end).sum(1)]));setq(k,turn*parq)
# Build a walking pose separately before blending it into the authored dances.
for k,v in orig.items():local[k]=multi(ref[k][1]).astype(float)
hip='J_Bip_C_Hips';hipshift=pos['hips']-np.array([np.mean(cap[:,d['names'].index('hips'),j]) for j in range(3)])
hipshift*=np.array([.56,.38,.54]);hipshift[:,2]-=4.8
local[hip][:,:3]+=fk('Root')[1].inv().apply(hipshift/100)
for n,source,amt in [('Hips','hips',.71),('Spine','spine',.72),('Chest','chest',.72),('UpperChest','chest',.87),('Neck','neck',.65),('Head','head',.67)]:
 k='J_Bip_C_'+n;rot=R.from_rotvec(donorrot(source).as_rotvec()*amt)
 if n=='Head':rot=R.from_euler('z',(6*np.sin(.45*t)+3*np.sin(.97*t))[:,None],degrees=True)*rot
 setq(k,rot*rigrot(k))
for side,sign in [('L',1),('R',-1)]:
 p='J_Bip_'+side+'_'
 for key,kid,src1,src2 in [('Shoulder','UpperArm','shoulder','arm'),('UpperArm','LowerArm','arm','elbow'),('LowerArm','Hand','elbow','hand')]:
  direct(p+key,p+kid,pos[side+src2]-pos[side+src1])
 thigh,knee,foot=[p+k for k in ('UpperLeg','LowerLeg','Foot')];angle=R.from_rotvec(donorrot(side+'foot').as_rotvec()*[.65,.46,.43])*rigrot(foot)
 ankle=pos[side+'foot'];toe=pos[side+'toe'];target=np.c_[sign*8.8+.48*(ankle[:,0]-sign*3.5),ankle[:,1]*stride/450+sign*2.0,np.zeros(N)]
 sole=np.einsum('nij,pj->npi',angle.as_matrix(),np.array(hulls[foot]))
 target[:,2]=-sole[:,:,2].min(1)+.54*np.maximum(0,np.minimum(ankle[:,2]-7.5,toe[:,2]-.65))-.6
 start=fk(thigh)[0];v=unit(target-start);l1=100*np.linalg.norm(ref[knee][1][:3]);l2=100*np.linalg.norm(ref[foot][1][:3]);dist=np.clip(np.linalg.norm(target-start,axis=1),abs(l1-l2)+.15,l1+l2-.15)
 along=(l1*l1-l2*l2+dist*dist)/(2*dist);pole=multi([sign*.10,1,0]);normal=unit(pole-v*(pole*v).sum(1)[:,None])
 joint=start+v*along[:,None]+normal*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None];end=start+v*dist[:,None]
 direct(thigh,knee,joint-start);direct(knee,foot,end-joint);setq(foot,angle)
for k,v in orig.items():
 w=stroll[:,None]
 if any(n in k for n in ('Index','Ring','Little','Middle','Thumb','Sec','Adj')):w=w*.17
 row=local[k];row[:,3:]*=np.where((v[:,3:]*row[:,3:]).sum(1)<0,-1,1)[:,None]
 row=v+(row-v)*w;row[:,3:]=unit(row[:,3:]);local[k]=row
world.clear();ground_yaw=R.from_euler('z',yaw[:,None],degrees=True)
def contact(k):
 p,r=fk(k);v=np.einsum('nij,pj->npi',(ground_yaw*r).as_matrix(),np.array(hulls[k]))+ground_yaw.apply(p)[:,None,:]
 return (v[:,:,2]+z[:,None]-height(x[:,None]+v[:,:,0],y[:,None]+v[:,:,1])).min(1)
gaps=np.minimum.reduce([contact(k) for k in hulls]);local[hip][:,:3]+=fk('Root')[1].inv().apply(np.c_[t*0,t*0,-gaps-.20])/100
world.clear();head=fk('J_Bip_C_Head')[1]*rigrot('J_Bip_C_Head').inv();q=head.as_quat();q*=np.where(q[:,3]<0,-1,1)[:,None]

import array
(src/'head_orientation.f32').write_bytes(q.astype('<f4').tobytes())
with gzip.open(src/'Trail.motion.gz','wb',compresslevel=4) as f:
 buf=json.dumps(hdr).encode();f.write(struct.pack('<I',len(buf))+buf)
 for k in hdr['bones']:f.write(local[k].astype('<f4').tobytes())
ts=np.arange(0,tim['duration']+.1,1/24)
(src/'trail.json').write_text(json.dumps(np.stack([np.interp(ts,t,v) for v in (x,y,z,yaw,stroll)],axis=1).round(4).tolist(),separators=(',',':')))
print('Walk cm, strikes, max supported boot error cm',travel[-1],strong.sum(),np.abs(np.minimum.reduce([contact(k) for k in hulls])+.20).max())
