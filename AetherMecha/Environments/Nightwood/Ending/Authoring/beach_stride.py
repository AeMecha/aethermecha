"""A barefoot walk over the filmed sand, with world-space contacts and an analytical leg solve."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from geography import ROOT, FLOAT, RETURN, walk, retreat, LAST_HEEL
from littoral_ground import terrain_surface
import json

def place_stride(time,rows,ref,mask):
 t=time[mask];n=len(t)
 cw=np.array([walk(v) if v<FLOAT/24 else retreat(v) for v in t])
 heading=R.from_euler('z',cw[:,3,None],degrees=True)
 def ease(x):
  x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
 def running_phase(seconds):
  base=.527*seconds+.016*np.sin(.63*seconds)+.020*np.sin(.25*seconds+.3)
  phase_at_heel=.527*LAST_HEEL+.016*np.sin(.63*LAST_HEEL)+.020*np.sin(.25*LAST_HEEL+.3)
  return base+ease((seconds-LAST_HEEL+7.)/5.)*(round(phase_at_heel)-phase_at_heel)
 # The last stance finishes with both soles bearing weight. Anchor lookup still
 # uses the strictly increasing unsaturated clock so the last foot stays put.
 phase_t=np.minimum(t,LAST_HEEL)+.25*(1.-np.exp(-np.maximum(t-LAST_HEEL,0.)/.25))
 cycle=running_phase(phase_t)
 settle=ease((t-LAST_HEEL+.1)/1.45)
 
 sec=np.arange(-4,time[-1]+5,1/30)
 clock=running_phase(sec)
 vv=json.loads((ROOT/'Source/plantar_weights.json').read_text())
 root='J_Bip_C_Hips'
 def rest(k):return R.from_quat(ref[k][2][3:])
 def normal(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=1)[:,None])
 def absolute(k,rot):
  p=ref[k][0];rows[k][mask,3:]=(fk(p)[1].inv()*rot).as_quat()
  memo.pop(k,None)
 def fk(k):
  if k not in memo:
   parent,local,world=ref[k]
   if parent not in ref:memo[k]=(np.tile(world[:3],(n,1)),R.from_quat(np.tile(world[3:],(n,1))))
   else:
    pos,r=fk(parent);v=rows[k][mask] if k in rows else np.tile(local,(n,1))
    memo[k]=(pos+r.apply(100*v[:,:3]),r*R.from_quat(v[:,3:]))
  return memo[k]
 def aim(k,c,target):
  parent=fk(ref[k][0])[1]; neutral=parent*R.from_quat(ref[k][1][3:])
  a=normal(neutral.apply(np.tile(ref[c][1][:3],(n,1))));b=normal(target)
  q=np.c_[np.cross(a,b),1.+(a*b).sum(1)];absolute(k,R.from_quat(q/np.linalg.norm(q,axis=1)[:,None])*neutral)
 memo={}
 phase=2*np.pi*cycle;zero=np.zeros(n)
 def angles(x,y,z):return R.from_euler('xyz',np.stack(np.broadcast_arrays(x+zero,y+zero,z+zero),axis=1),degrees=True)
 # Lower the hips into a relaxed knee; keep weight transfer in the pelvis. Do not drive the camera with it.
 hipmove=np.c_[.71*np.sin(phase-.80)*(1.-settle)+.42*settle,zero,-5.2+.40*np.cos(2*phase-2.8)*(1.-settle)+settle*.10*np.sin(.93*(t-LAST_HEEL))]
 rows[root][mask,:3]=np.asarray(ref[root][1][:3])+fk(ref[root][0])[1].inv().apply(.01*hipmove)
 absolute(root,angles(1.1+.28*np.sin(phase*2)*(1.-settle),.93*np.sin(phase-.7)*(1.-settle),1.65*np.sin(phase+.12)*(1.-settle))*rest(root))
 # Keep the shoulder line quiet and let the captured arm swing carry the performance.
 for k in ('Spine','Chest','UpperChest','Neck','Head'):
  key='J_Bip_C_'+k;v=rows[key][mask,3:].copy()
  base=R.from_quat(ref[key][1][3:]);delta=(base.inv()*R.from_quat(v)).as_rotvec()
  # Filter on contiguous shot runs so the remote forest poses cannot bleed into a beach walk.
  splits=np.split(np.arange(n),np.where(np.diff(t)>.06)[0]+1)
  for chunk in splits:delta[chunk]=gaussian_filter1d(delta[chunk],3.7,axis=0,mode='nearest')
  rows[key][mask,3:]=(base*R.from_rotvec(delta*(.72 if k!='Head' else .84))).as_quat()
 # The old take swung the arms at a different cadence from the planted feet.
 # Retain its relaxed shoulder/elbow shapes and small variations, then lead
 # the counter-swing from the shoulder with a slight delay at the wrist.
 for side,sign in [('L',1),('R',-1)]:
  for joint,amplitude,lag in [('Shoulder',1.4,.05),('UpperArm',8.8,.13),('LowerArm',2.5,.38),('Hand',1.8,.65)]:
   bone='J_Bip_'+side+'_'+joint; parent=fk(ref[bone][0])[1]
   local=R.from_quat(rows[bone][mask,3:]);mean=local.mean()
   delta=(mean.inv()*local).as_rotvec()
   for chunk in splits:delta[chunk]=gaussian_filter1d(delta[chunk],3.1,axis=0,mode='nearest')
   neutral=parent*mean*R.from_rotvec(delta*(.31*(1.-settle)+.09)[:,None])
   angle=-sign*amplitude*np.cos(phase-lag)*(1.-settle)
   absolute(bone,angles(angle,0,0)*neutral)
 for sg,side in [(1,'L'),(-1,'R')]:
  pre='J_Bip_'+side+'_';u,k,f,to=[pre+name for name in ('UpperLeg','LowerLeg','Foot','ToeBase')]
  st=cycle+(0. if sg==1 else .5);step=np.floor(st);ph=st-step
  def anchor(idx):
   ts=np.interp(idx-(0 if sg==1 else .5)+.291,clock,sec)
   q=[]
   for v,current in zip(ts,t):
    # Use the same path branch at a forest edit and for the first and final partial stride.
    if current>=RETURN/24:pt=retreat(v)
    else:pt=walk(v)
    x,y,z,a=pt;rad=np.deg2rad(a);lane=sg*(6.8+.26*np.sin(idx[len(q)]*1.27+sg))
    q.append([x+lane*np.cos(rad),y+lane*np.sin(rad),a])
   return np.array(q)
  a=anchor(step);b=anchor(step+1)
  w=np.clip((ph-.620)/.380,0,1);blend=w*w*w*(10-15*w+6*w*w)
  xy=a[:,:2]+blend[:,None]*(b[:,:2]-a[:,:2])
  yaw=a[:,2]+blend*(b[:,2]-a[:,2])+sg*2.6
  # Contact geometry is in centimeters. Measure heel and ball on the actual unshod surface.
  sole=np.array([p for p,_ in vv if sg*p[0]>0]);restfoot=np.array(ref[f][2][:3])
  heel=sole[(sole[:,1]<-3.)];ball=sole[(sole[:,1]>5.)&(sole[:,1]<10.)]
  hp=heel[np.argmin(heel[:,2])].copy();bp=ball[np.argmin(ball[:,2])].copy()
  center=(hp+bp)/2;center[0]=restfoot[0]
  def smooth(a,b):v=np.clip((ph-a)/(b-a),0,1);return v*v*(3-2*v)
  pivot=hp+(bp-hp)*smooth(.115,.474)[:,None]
  pivot=(1-blend[:,None])*pivot+blend[:,None]*hp
  pitch=PchipInterpolator([0,.13,.35,.46,.595,.71,.87,1.],[8.2,0,0,-2.1,-24.,-18.,6.7,8.2])(ph)
  pitch*=1.-ease((t-LAST_HEEL)/.58)
  # The bare rest sole has a slight incline from heel to ball. Counter it at midstance.
  pitch+=np.rad2deg(np.arctan2(hp[2]-bp[2],bp[1]-hp[1]))
  turn=R.from_euler('z',yaw[:,None],degrees=True);localpitch=R.from_euler('x',pitch[:,None],degrees=True)
  pxy=xy+turn.apply(pivot-center)[:,:2]
  surface=np.array([terrain_surface(x,y) for x,y in pxy])
  swing=np.sin(np.pi*w)**1.65
  z=surface-.42+(4.35+.25*np.sin(step*1.27))*swing
  target=heading.inv().apply(np.c_[pxy,z]-cw[:,:3]-(turn*localpitch).apply(pivot-restfoot))
  start=fk(u)[0]
  l1=100*np.linalg.norm(ref[k][1][:3]);l2=100*np.linalg.norm(ref[f][1][:3])
  ext=11*smooth(.43,.595)*(1-smooth(.605,.78))*(1.-settle)
  def solve(ankle):
   # Drop cached descendants when updating the knee chain.
   for joint in (u,k,f,to):memo.pop(joint,None)
   vec=ankle-start;d=normal(vec)
   length=np.clip(np.linalg.norm(vec,axis=1),abs(l1-l2)+.02,l1+l2-.10)
   pole=np.tile([sg*.065,1.,0.],(n,1));bend=normal(pole-d*np.sum(pole*d,axis=1)[:,None])
   along=(l1*l1-l2*l2+length*length)/(2*length)
   knee=d*along[:,None]+bend*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None]
   aim(u,k,knee);aim(k,f,d*length[:,None]-knee);absolute(f,heading.inv()*turn*localpitch*rest(f))
   absolute(to,heading.inv()*turn*localpitch*R.from_euler('x',ext[:,None],degrees=True)*rest(to))
  solve(target)
  # Correct contact at each ankle, using the deformed bare foot. Moving the whole
  # body to the deepest vertex at every frame used to jolt the face and shoulders.
  pads=[(p,g) for p,g in vv if sg*p[0]>0]
  points=np.array([p for p,g in pads])
  wts=np.array([[g.get(bone,0.) for bone in (k,f,to)] for p,g in pads])
  wts/=wts.sum(axis=1)[:,None]
  # Use the local tangent plane of the triangulated strand at the footprint.
  dx=np.array([terrain_surface(x+1,y)-terrain_surface(x-1,y) for x,y in pxy])*.5
  dy=np.array([terrain_surface(x,y+1)-terrain_surface(x,y-1) for x,y in pxy])*.5
  for passes in range(2):
   min_gap=np.zeros(n)
   for j in range(0,n,128):
    sl=slice(j,min(j+128,n));v=0.
    for bi,bone in enumerate((k,f,to)):
     bp_,br=fk(bone)
     local=rest(bone).inv().apply(points-ref[bone][2][:3])
     rotated=np.einsum('fij,pj->fpi',br.as_matrix()[sl],local)
     v+=(rotated+bp_[sl,None,:])*wts[None,:,bi,None]
    world=np.einsum('fij,fpj->fpi',heading.as_matrix()[sl],v)+cw[sl,None,:3]
    floor=surface[sl,None]+dx[sl,None]*(world[:,:,0]-pxy[sl,None,0])+dy[sl,None]*(world[:,:,1]-pxy[sl,None,1])
    min_gap[sl]=(world[:,:,2]-floor).min(axis=1)
   target[:,2]+=(z-surface)-min_gap
   solve(target)
  assert np.all(np.isfinite(rows[f][mask])),side
