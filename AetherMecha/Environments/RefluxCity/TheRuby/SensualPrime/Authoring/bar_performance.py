"""An off-mic exit with planted feet down the stage steps, followed by a private turn-taking conversation."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from math import pi,sin,cos
from hand_motion import natural_hand
S=Path(__file__).resolve().parents[1]/'Source'
points=np.array([(5590,119),(5600,190),(5605,222),(5605,252),(5604,285),(5545,414),(5365,535),(5220,553),(4965,555),(4934,714),(4875,788),(4700,808),(4455,829),(4293,860)],float)
dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
curve=PchipInterpolator(dist,points,axis=0);fps=24;travel=18.;duration=19.5
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ground(x,y):
 if x>5500 and y<277:return 201 if y<200 else (187 if y<239 else 167)
 if x>=5214:return 140
 if x>=4972 and abs(y-555)<119:return min(140,17.5*(1+int((x-4972)/30)))
 return 3.
def point(t):
 # A short acceleration and brake, with steady travel between them.
 t=np.clip(t,0,travel);r=.9
 length=(t*t/(2*r) if t<r else (travel-r-(travel-t)**2/(2*r) if t>travel-r else t-r/2))
 d=dist[-1]*length/(travel-r);xy=curve(d);direction=curve.derivative()(d)
 yaw=np.rad2deg(np.arctan2(direction[1],direction[0]))-90
 def blend(a,b,f):return a+((b-a+180)%360-180)*f
 yaw=blend(91,yaw,smooth(t/.98))
 target=np.rad2deg(np.arctan2(815-860,4215-4293))-90
 yaw=blend(yaw,target,smooth((t-16.8)/1.2))
 return xy,float(yaw)
def rotate(yaw):return R.from_euler('z',yaw,degrees=True)
def footplant(t,side):
 xy,yaw=point(t);v=rotate(yaw).apply([side*10,2 if side>0 else -2,0]);x,y=xy+v[:2];return np.array([x,y,ground(x,y)])
def foot(t,side):
 half=.53;period=2*half;off=.58+(half if side>0 else 0)
 if t<off:return footplant(0,side)
 start=off+np.floor((t-off)/period)*period;progress=np.clip((t-start)/(.49),0,1)
 prev=footplant(max(0,start-.42),side);nxt=footplant(start+.64,side)
 if start+.64>travel:nxt=footplant(travel,side)
 if start<off+.001:prev=footplant(0,side)
 h=smooth(progress);v=prev+(nxt-prev)*h;v[2]+=(7+max(0,nxt[2]-prev[2])*.35)*sin(pi*progress)
 return v
def unit(v):return v/max(1e-9,np.linalg.norm(v))
def aim(a,b):
 a=unit(a);b=unit(b);return R.from_rotvec(unit(np.cross(a,b))*np.arccos(np.clip(a@b,-1.,1.)))
# Wrist paths are in centimetres in a common, face-forward coordinate system.
# Poses include a listening rest, a palm-up question, a small counting gesture and release.
def gesture_curve(stops):
 t=np.array([q[0] for q in stops]);v=np.array([q[1:] for q in stops])
 return PchipInterpolator(np.r_[t[:-1]-12,t,t[1:]+12],np.concatenate([v[:-1],v,v[1:]]),axis=0)
bar_paths={
 ('Patron','R'):gesture_curve([(0,19,8,81,0),(.9,20,11,84,.04),(2.2,22,13,90,.16),(3.8,21,10,85,.05),(5.3,21,9,83,0),(6.05,20,14,93,.22),(6.68,16,25,115,.78),(7.3,22,31,124,1),(7.95,27,27,117,.75),(8.62,16,20,112,.50),(9.28,20,28,120,.86),(10.13,26,23,105,.52),(11.22,20,11,86,.10),(12,19,8,81,0)]),
 ('Patron','L'):gesture_curve([(0,21,9,84,.04),(1.8,22,10,88,.1),(3.25,17,19,103,.48),(4.2,19,16,97,.29),(5.4,22,10,85,.06),(6.9,23,11,87,.12),(7.85,24,15,96,.3),(8.6,19,22,107,.58),(9.18,16,24,111,.67),(10.3,23,18,98,.31),(11.42,21,10,85,.05),(12,21,9,84,.04)]),
 ('Chuck','L'):gesture_curve([(0,22,10,91,.1),(.8,23,14,97,.2),(1.45,21,28,114,.73),(2.14,27,31,120,.86),(2.86,25,24,108,.46),(3.58,20,19,105,.33),(4.48,25,29,115,.76),(5.47,29,19,102,.32),(6.3,23,10,91,.07),(8.2,22,12,95,.19),(9.1,24,15,99,.25),(10.7,23,11,92,.11),(12,22,10,91,.1)]),
 ('Chuck','R'):gesture_curve([(0,23,9,86,.07),(1.4,25,12,90,.11),(2.75,24,16,99,.25),(4.1,20,23,107,.54),(5.3,25,16,96,.23),(6.28,24,10,87,.08),(8.45,22,10,89,.12),(10.1,24,14,94,.18),(11.2,24,10,88,.08),(12,23,9,86,.07)])}
def make(kind):
 patron=kind=='BarPatron';walk=kind=='ChuckWalk';char='Patron' if patron else 'Chuck';data=json.loads((S/(char+'_exit_rig.json')).read_text())
 b=data['bones'];face=-1 if patron else 1;axis=np.array([face,face,1]);N=round((duration if walk else 12.)*fps)+1;tracks={};path=[];facial={}
 def P(n):return np.array(b[n][2][:3])
 def W(n):return R.from_quat(b[n][2][3:7])
 def indicate(time,lo,hi):return smooth((time-lo)/.40)*(1-smooth((time-hi)/.46))
 for f in range(N):
  t=f/fps;phase=2*pi*t/1.06
  moving=smooth(t/1.05)*(1-smooth((t-17.1)/.9)) if walk else 0
  speaking=indicate(t,0.65,5.6) if not patron else indicate(t,6.0,10.4)
  nod=indicate(t,7.,9.4) if not patron else indicate(t,2.9,4.8)
  if walk:
   xy,yaw=point(t);feet={s:foot(t,sign) for s,sign in [('L',1),('R',-1)]}
   # Body height averages both supports during a descent; toe clearance is handled independently.
   floor=(sum((footplant(t+v,1)[2]+footplant(t+v,-1)[2]) for v in (-.15,0,.15))/6)
   path.append([*xy,floor,yaw])
  shift=axis*np.array([2.3*sin(phase)*moving if walk else 1.5*sin(t*2*pi/6),0,-2.4+1.75*cos(phase*2)*moving if walk else -2.3+.60*cos(t*2*pi/4)])
  angles={'J_Bip_C_Hips':[1.2,2.3*sin(phase)*moving,5.2*sin(phase)*moving],
   'J_Bip_C_Spine':[3+1.2*sin(phase*2)*moving,0,-4*sin(phase)*moving],
   'J_Bip_C_Chest':[-1.+1.5*speaking,1.2*sin(t*pi/3),-4.0*sin(phase-.4)*moving+2.6*speaking],
   'J_Bip_C_Neck':[-1.2+nod*2.2*sin(t*5),0,-2.*sin(phase-.6)*moving],
   'J_Bip_C_Head':[-1.5+nod*4*sin(t*5-.3)+1.6*speaking*sin(t*3),1.5*sin(t*pi/6),3*sin(t*pi/3)]}
  hands={side:bar_paths[char,side](t%12) for side in ('L','R')} if not walk else {}
  if not walk:
   lead=hands['R' if patron else 'L'][3];angles['J_Bip_C_Chest'][2]+=(-1 if patron else 1)*(4.5*lead+1.5*sin(t*pi/3))
   angles['J_Bip_C_Spine'][0]+=2.1*lead
   for side,sign in [('L',1),('R',-1)]:
    angles['J_Bip_'+side+'_Shoulder']=[0,sign*(-1.5-4.8*hands[side][3]),sign*(1.2+2.5*hands[side][3])]
  world={};pos={};solves={}
  for n,v in b.items():
   parent,ref,wr,old,ow=v;par=world.get(parent,R.identity());ps=np.array(b[parent][2][7:10]) if parent in world else np.ones(3)
   local=R.from_quat(ref[3:7]);l=np.array(ref[:3])
   if n=='J_Bip_C_Hips':l+=par.inv().apply(shift)/ps
   pos[n]=(pos[parent]+par.apply(l*ps)) if parent in world else l
   if n in angles:local=local*W(n).inv()*R.from_euler('xyz',axis*angles[n],degrees=True)*W(n)
   for side,sign in [('L',1),('R',-1)]:
    pre='J_Bip_'+side+'_'
    for upper,middle,end,leg in [('UpperLeg','LowerLeg','Foot',True),('UpperArm','LowerArm','Hand',False)]:
     top,mid,tip=[pre+k for k in (upper,middle,end)]
     if n!=top:continue
     if leg:
      if walk:
       ft=feet[side];target=rotate(yaw).inv().apply([*(ft[:2]-xy),ft[2]-floor+P(tip)[2]]);pole=np.array([sign*.05,1,.015])
      else:target=P(tip)+axis*[sign*6.5,sign*2.,0];pole=axis*[sign*.08,1,0]
     else:
      if walk:target=np.array([sign*(29.8+1.5*cos(phase)),11+sign*15*sin(phase)*moving,99+2.1*cos(2*phase)*moving])
      else:
       x,y,z,gesture=hands[side]
       target=axis*np.array([sign*x,y,z])+shift*.55
      pole=axis*[sign*.89,-.15,-.65]
     origin=pos[top];direction=unit(target-origin);l1=np.linalg.norm(P(mid)-P(top));l2=np.linalg.norm(P(tip)-P(mid));d=np.clip(np.linalg.norm(target-origin),abs(l1-l2)+.01,l1+l2-.05)
     if not leg:
      # Ease into full extension as the hand leaves its resting pose.
      free_length=l1+l2-8.
      excess=max(0.,np.linalg.norm(target-origin)-free_length)
      if excess:d=min(free_length+8.*(1.-np.exp(-excess/8.)),l1+l2-.08)
     along=(l1*l1-l2*l2+d*d)/(2*d);joint=origin+along*direction+np.sqrt(max(0,l1*l1-along*along))*unit(pole-direction*(pole@direction));target=origin+direction*d
     for bn,child,vec in [(top,mid,joint-origin),(mid,tip,target-joint)]:solves[bn]=aim(P(child)-P(bn),vec)*W(bn)
     if leg:solves[tip]=W(tip)
     else:
      openness=0. if walk else hands[side][3]
      gesture=axis*np.array([-sign*(.20+.35*openness),.44+.37*openness,-.84+.93*openness])
      solves[mid],solves[tip]=natural_hand(solves[mid],W(mid),W(tip),P(pre+'Middle1')-P(tip),target-joint,gesture,
             sign*(14+39*openness+2*sin(t*pi/3)),12+10*openness)
    if n.startswith(pre) and n[-1] in '123' and any(z in n for z in ['Index','Ring','Thumb','Middle','Little']):
     if walk and side=='R':local=R.from_quat(old[3:7])
     else:
      digit=next(j for j in ['Index','Middle','Ring','Little','Thumb'] if j in n);k=int(n[-1])
      spread=('Index','Middle','Ring','Little','Thumb').index(digit)
      strength=0. if walk else float(bar_paths[char,side]((t-.033*(spread+k))%12)[3])
      curl=(17+spread*3.1+3*sin(t*pi/3+spread*.5))*(1-.72*strength)*[1.,.83,.55][k-1]
      rotvec=axis*np.array([0,sign*curl,sign*(1.6-spread)*strength*3 if k==1 else 0])
      if digit=='Thumb':rotvec=axis*np.array([0,sign*(5+5*strength),sign*(8-7*strength)])
      local=local*W(n).inv()*R.from_euler('xyz',rotvec,degrees=True)*W(n)
   if n in solves:local=par.inv()*solves[n]
   # Ease directly out of the approved last microphone pose.
   if walk and t<.60:
    start=R.from_quat(old[3:7]);local=R.from_rotvec((local*start.inv()).as_rotvec()*smooth(t/.6))*start
    l=np.array(old[:3])+(l-old[:3])*smooth(t/.6)
   world[n]=par*local;tracks.setdefault(n,[]).append([*l,*local.as_quat(),*ref[7:10]])
  if not walk:
   for suf,speed,amp in [('Fcl_MTH_A',11.2,.32),('Fcl_MTH_I',7.3,.17),('Fcl_MTH_O',5.4,.19)]:
    facial.setdefault(suf,[]).append([t,float(speaking*amp*(.5+.5*sin(t*speed))**2*(.60+.40*cos(t*2.1)**2))])
  blink=sum(np.exp(-((t-tt)/.074)**2) for tt in ([1.05,5.98,10.3] if patron else [2.5,6.6,10.6,15.4]))
  facial.setdefault('Fcl_EYE_Close',[]).append([t,float(min(.98,blink))])
 for n,v in list(tracks.items()):
  if np.max(np.abs(np.asarray(v)-v[0]))<1e-5:tracks[n]=v[:1]
 if walk:
  last=91.
  for r in path:r[-1]=last+(r[-1]-last+180)%360-180;last=r[-1]
  (S/'bar_walk_path.json').write_text(json.dumps(path))
 mesh='/Game/AetherMecha/Characters/Chuck/SK_Chuck' if not patron else '/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/SK_Sample4'
 with gzip.open(S/('A_'+kind+'.json.gz'),'wt') as w:json.dump(dict(N=N,sk=data['sk'],mesh=mesh,face=facial,tracks=tracks),w,separators=(',',':'))
for kind in ['ChuckWalk','BarChuck','BarPatron']:make(kind)
