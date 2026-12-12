"""Place a measured travelling stride and breathing back-float over the approved facial recording."""
from geography import *
import gzip,struct
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
def source_tracks(path):
 with gzip.open(path,'rb') as f:
  h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
  return {b:np.frombuffer(f.read(h['frames']*28),'<f4').reshape((-1,7)).copy() for b in h['bones']}
src=source_tracks(SETS/'DistantSoulTakeTwo/Source/Lhaeira.gz')
ref=json.loads((NW/'Source/cast_motion.json').read_text())['target']
count=10596;t=np.arange(count)/30
# Choose a continuous stretch of the studio's planted walk with a relaxed pace.
# Vary sample phase smoothly with the ground speed; curves for mouth and blinks stay on the original clock.
sample=(30*(98+t*.57))%(len(t)-1)
# Avoid looping at the end of the donor's take; the beach walk ends before that point.
sample[t>=RETURN/24]=30*(112+(t[t>=RETURN/24]-RETURN/24)*.51)
def interp(arr,idx):
 lo=np.floor(idx).astype(int);q=(idx-lo)[:,None];hi=(lo+1)%len(arr)
 v0=arr[lo];v1=arr[hi].copy();v1[:,3:]*=np.where(np.sum(v0[:,3:]*v1[:,3:],axis=1)<0,-1,1)[:,None]
 out=v0*(1-q)+v1*q;out[:,3:]/=np.linalg.norm(out[:,3:],axis=1)[:,None];return out
rows={b:interp(a,sample) for b,a in src.items()}; rest={k:np.array(v[1]) for k,v in ref.items()}
# The original recording drives her dance in the grove, including the leading hand
# and the shift of weight through her hips. Shore and water shots use the same vocal clock.
dance=source_tracks(NW/'Source/dance.bin.gz')
in_grove=np.array([grove(int(round(v*24))) for v in t])
for b in rows:
 if b in dance:rows[b][in_grove]=dance[b][in_grove]
# Phrase-length changes of attention overlay the planted leg take. Elbows follow her
# shoulders and the fingers receive a smaller delayed share of each arm swing.
walking=(~in_grove)&((t<FLOAT/24)|(t>=RETURN/24))
wt=t[walking]
def add_local(b,x,y,z):
 r=np.stack(np.broadcast_arrays(x+0*wt,y+0*wt,z+0*wt),axis=1)
 rows[b][walking,3:]=(Rot.from_quat(rows[b][walking,3:])*Rot.from_euler('xyz',r,degrees=True)).as_quat()
add_local('J_Bip_C_Chest',1.2*np.sin(.67*wt),1.8*np.sin(.41*wt+.3),2.2*np.sin(.32*wt))
add_local('J_Bip_C_Head',2.4*np.sin(.32*wt+.1),2*np.sin(.19*wt),6*np.sin(.20*wt-.4))
for side,sx in [('L',1),('R',-1)]:
 root='J_Bip_'+side+'_';phase=.74*wt+sx*.75
 add_local(root+'Shoulder',2.6*np.sin(phase),2.2*np.sin(.56*wt+sx),sx*1.8*np.cos(phase))
 add_local(root+'LowerArm',sx*(3.6+3.1*np.sin(phase-.4)),1.6*np.sin(phase),sx*1.8*np.sin(.48*wt))
 add_local(root+'Hand',2.9*np.sin(phase-.8),sx*3.1*np.sin(phase-.5),sx*3.3*np.cos(.49*wt))
 for j,stem in enumerate(('Index','Middle','Ring','Little')):
  for seg in (1,2,3):
   add_local(root+stem+str(seg),-(3.7+1.6*j+2.7*np.sin(phase-.9-.16*j)),0,sx*1.2*np.sin(phase-.4*j) if seg==1 else 0)
def bind(k):return Rot.from_quat(ref[k][2][3:])
def unit(a):return a/np.maximum(1e-8,np.linalg.norm(a,axis=1))[:,None]
for mode,mask in [('float',(t>=FLOAT/24-.04)&(t<CLIFF/24)),('cliff',(t>=CLIFF/24-.04)&(t<RETURN/24))]:
 w=t[mask];n=len(w);rotations={};world={}
 def angles(x,y,z):return Rot.from_euler('xyz',np.stack(np.broadcast_arrays(x+0*w,y+0*w,z+0*w),axis=1),degrees=True)
 def setrot(k,g):
  parent=ref[k][0];pg=world.get(parent,bind(parent));local=pg.inv()*g;world[k]=g
  rows[k][mask,3:]=local.as_quat()
 def aim(k,child,v):
  parent=ref[k][0];pg=world.get(parent,bind(parent));neutral=pg*Rot.from_quat(rest[k][3:]);a=unit(neutral.apply(np.tile(rest[child][:3],(n,1))));b=unit(np.stack(np.broadcast_arrays(*[z+0*w for z in v]),axis=1))
  q=np.c_[np.cross(a,b),1+(a*b).sum(1)];q/=np.linalg.norm(q,axis=1)[:,None];setrot(k,Rot.from_quat(q)*neutral)
 def rise(start, end, lag):
  u=np.clip((w-lag-start)/(end-start),0.,1.)
  return u*u*u*(10.+u*(-15.+6.*u))
 def reach(lag=0.):
  return rise(254.00,257.41,lag)-rise(260.24,264.70,lag)
 def prepare():
  return rise(254.00,254.66,0)-rise(254.68,255.57,0)
 for k in rows:
  rows[k][mask]=rest[k]
 for k,s in [('Hips',.20),('Spine',.30),('Chest',.6),('UpperChest',.8),('Neck',.9),('Head',1.)]:
  b='J_Bip_C_'+k
  pitch=(-5 if mode=='float' else -1.2)*s+1.4*s*np.sin(.83*w)
  roll=.9*s*np.sin(.55*w);turn=4*s*np.sin(.18*w+.6)
  if mode=='cliff' and k!='Hips':
   lift=reach(-.31);counter=prepare()
   pitch+=s*((46. if k in ('Head','Neck') else 20.)*lift-3.6*counter);roll+=s*(3.6*lift-1.8*counter)
   turn+=s*(-9.5*lift+3.3*counter)
  setrot(b,angles(pitch,roll,turn)*bind(b))
 for sign,side in ((1,'L'),(-1,'R')):
  pre='J_Bip_'+side+'_';sx=sign
  phase=.49*w+sx*.63+.21*np.sin(.14*w+sx)
  setrot(pre+'Shoulder',angles(1.6*np.sin(phase),sx*(1.8+3.1*np.sin(phase+.22)),sx*(2+2*np.cos(phase)))*bind(pre+'Shoulder'))
  if mode=='float':
   aim(pre+'UpperArm',pre+'LowerArm',[sx*(.84+.25*np.sin(phase)),.035+.08*np.cos(phase),-.59+.18*np.sin(phase)])
   aim(pre+'LowerArm',pre+'Hand',[sx*(.80+.23*np.sin(phase-.4)),.10+.13*np.sin(phase-.7),-.37+.41*np.sin(phase-.56)])
   b=pre+'Hand';rows[b][mask,3:]=(Rot.from_quat(rest[b][3:])*angles(6+7*np.sin(phase-.8),sx*11*np.cos(phase-.64),sx*8*np.sin(phase-.9))).as_quat()
   # Small alternating flutter from the hip; the lower leg, ankle and toes follow through the water.
   kick=1.60*w+.29*np.sin(.31*w)+(.0 if sx>0 else np.pi)
   amp=.76+.20*np.sin(.28*w+.65)
   aim(pre+'UpperLeg',pre+'LowerLeg',[sx*(.132+.034*np.sin(.44*w+sx)),.026+amp*.205*np.sin(kick),-1])
   aim(pre+'LowerLeg',pre+'Foot',[sx*(.090+.037*np.sin(.41*w+sx)),-.149+amp*.27*np.sin(kick-.68),-1])
   setrot(pre+'Foot',angles(-12+amp*10.8*np.sin(kick-1.12),sx*2.2*np.sin(kick-.7),sx*2.)*bind(pre+'Foot'))
   tb=pre+'ToeBase'
   rows[tb][mask,3:]=(Rot.from_quat(rest[tb][3:])*angles(3.8*np.sin(kick-1.43),0.,0.)).as_quat()
  else:
   # Clock the shoulder blade before the elbow and the open palm. The nearer
   # arm sweeps aft while the far arm reaches clear of her brow, into the sky.
   leading=side=='L';lag=0. if leading else .21
   shoulder=reach(lag);upper=reach(lag+.10);lower=reach(lag+.25);palm=reach(lag+.39)
   setrot(pre+'Shoulder',angles(1.6*np.sin(phase)+(9 if leading else -6)*shoulder,
       sx*(1.8+3.1*np.sin(phase+.22)-(27 if leading else 6)*shoulder),
       sx*(2+2*np.cos(phase)+8*shoulder))*bind(pre+'Shoulder'))
   if leading:
    # Rotate through a forward arc. Blending near-opposite direction vectors
    # through zero would whip the wrist through the middle of the lift.
    upper_angle=np.radians(-5.71+upper*146.4)
    start_pitch=np.degrees(np.arctan2(.34+.09*np.sin(.36*w+sx),.96))
    finish_pitch=180.+np.degrees(np.arctan2(.15-.09*np.sin(.36*w+sx),.95))
    lower_angle=np.radians(start_pitch+(finish_pitch-start_pitch)*lower)
    aim(pre+'UpperArm',pre+'LowerArm',[sx*(.18+.25*upper),np.sin(upper_angle),-np.cos(upper_angle)])
    aim(pre+'LowerArm',pre+'Hand',[sx*(.10+.04*np.sin(.32*w)-.13*lower),np.sin(lower_angle),-np.cos(lower_angle)])
   else:
    aim(pre+'UpperArm',pre+'LowerArm',[sx*(.18+.30*upper),-.10-.77*upper,-1.+.69*upper])
    aim(pre+'LowerArm',pre+'Hand',[sx*(.10+.04*np.sin(.32*w)+.13*lower),
        .34+.09*np.sin(.36*w+sx)-1.23*lower,-.96+.69*lower])
   hand=pre+'Hand'
   rows[hand][mask,3:]=(Rot.from_quat(rest[hand][3:])*angles(-8*palm,sx*13*palm,sx*6*palm)).as_quat()

   # Hold a staggered stance across the entire cliff passage. Solve for grounded
   # ankles with the leading knee softer, and direct both knees toward the toes.
   hip,knee,ankle=[pre+j for j in ('UpperLeg','LowerLeg','Foot')]
   hip_pos=np.broadcast_to(np.asarray(ref[hip][2][:3]),(n,3))
   up_length=np.linalg.norm(rest[knee][:3])*100.
   shin_length=np.linalg.norm(rest[ankle][:3])*100.
   rest_ankle=np.array(ref[ankle][2][:3]);goal=rest_ankle+np.array([sx*7.3,25. if leading else -23.,5.2])
   delta=goal-hip_pos;distance=np.linalg.norm(delta,axis=1)
   axis=unit(delta);pole=np.broadcast_to(np.array([sx*.21,1.,0.]),(n,3))
   bend_dir=unit(pole-np.sum(pole*axis,axis=1)[:,None]*axis)
   adjacent=(up_length**2-shin_length**2+distance**2)/(2*distance)
   height=np.sqrt(np.maximum(0.,up_length**2-adjacent**2))
   knee_pos=hip_pos+adjacent[:,None]*axis+height[:,None]*bend_dir
   aim(hip,knee,(knee_pos-hip_pos).T)
   aim(knee,ankle,(goal-knee_pos).T)
   setrot(ankle,angles(.2,0.,-sx*7.0)*bind(ankle))
  for stem in ('Index','Middle','Ring','Little','Thumb'):
   for j in (1,2,3):
    b=pre+stem+str(j)
    if b in rows:
     order=('Thumb','Index','Middle','Ring','Little').index(stem);beat=phase-.7-.17*order-.09*j
     # The phalanx points along local -Y. Positive X flexion draws its tip palmward on either hand.
     bend=(5+order*2.1+(5+order*.45)*np.sin(beat))*(1 if mode=='float' else .66)
     spread=sx*(order-2.2)*(2.3+1.8*np.cos(beat)) if j==1 else 0.
     if mode=='cliff':
      open_palm=reach(.64+.074*order+(.0 if side=='L' else .36))
      bend=bend*(1.-.64*open_palm)
      if j==1:spread+=sx*(order-2)*1.75*open_palm
     rows[b][mask,3:]=(Rot.from_quat(rest[b][3:])*angles(bend,1.6*np.cos(beat),spread)).as_quat()
from beach_stride import place_stride
place_stride(t,rows,ref,walking)
# The forest take comes from a booted dance. Let the bare heel and the
# metatarsal pad share the weight, keeping her yaw and the lighter foot's roll.
forest_world={}
for bone in rows:
 parent=ref[bone][0]
 local=Rot.from_quat(rows[bone][in_grove,3:])
 parent_rot=forest_world[parent] if parent in forest_world else bind(parent) if parent in ref else Rot.identity()
 absolute=parent_rot*local
 if bone in ('J_Bip_L_Foot','J_Bip_R_Foot'):
  delta=(absolute*bind(bone).inv()).as_euler('xyz',degrees=True)
  side=1. if '_L_' in bone else -1.
  weight=.5+.5*side*np.sin(.73*t[in_grove]+.64)
  delta[:,0]=(7.4+.17*delta[:,0])*(.78+.22*weight)
  delta[:,1]*=.27+.29*(1.-weight)
  absolute=Rot.from_euler('xyz',delta,degrees=True)*bind(bone)
  rows[bone][in_grove,3:]=(parent_rot.inv()*absolute).as_quat()
 forest_world[bone]=absolute
from forest_stance import plant_opening
plant_opening(rows,ref,t)
from strand_knees import refine as soften_beach_knees
soften_beach_knees(rows,ref,t)
# Recompute the original shader's head-space basis for the revised body.
world={}
for b in ('Root','J_Bip_C_Hips','J_Bip_C_Spine','J_Bip_C_Chest','J_Bip_C_UpperChest','J_Bip_C_Neck','J_Bip_C_Head'):
 parent=ref[b][0]
 world[b]=(world[parent]*Rot.from_quat(rows[b][:,3:])) if parent in world else bind(b)
q=(world[b]*bind(b).inv()).as_quat();q*=np.where(q[:,3]<0,-1,1)[:,None]
q.astype('<f4').tofile(ROOT/'Source/head.bin')
with gzip.open(ROOT/'Source/coast.motion.gz','wb',compresslevel=2) as f:
 h=json.dumps(dict(frames=count,bones=list(rows))).encode();f.write(struct.pack('<I',len(h))+h)
 for r in rows.values():f.write(r.astype('<f4').tobytes())
