"""Animation for the service landing in metres. A sole stays in world space during stance."""
from math import sin,cos,pi,exp
from walker_hatch import PIVOT,lower_pin,upper_pin
from walker_cues import HEEL1,HEEL2,LOAD1,LOAD2,SEALED,press
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R
origin=np.array([-54.8,93.0,-29.02])
s=Path(__file__).resolve().parents[1]/'Source'/'Walker'
def ease(t,a,b):
 x=np.clip((t-a)/(b-a),0.,1.);return x*x*(3.-2.*x)
def rot(x=0,y=0,z=0):return R.from_euler('xyz',[x,y,z],degrees=True)
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def ride(t):
 keys=[(28.,(1.22,-.86,-.81),93.),(29.62,(1.15,-.86,-.74),97.),(30.32,(.74,-.84,-.49),125.),(31.02,(.24,-.84,-.22),150.),(31.54,(.01,-.56,-.23),170.),(32.18,(0,-.105,-.43),180.),(33.,(0,-.105,-.43),180.)]
 for (a,p,v),(b,q,w) in zip(keys,keys[1:]):
  if t<=b:
   k=ease(t,a,b);return np.array(p)*(1-k)+np.array(q)*k,v+(w-v)*k
 return np.array(keys[-1][1]),180.
def curve(a,b,n,t):return (1-t)**2*a+2*(1-t)*t*b+t*t*n
def solve(a,b,l1,l2,pole):
 axis=unit(b-a);d=np.linalg.norm(b-a);advance=(d*d+l1*l1-l2*l2)/(2*d)
 assert d<l1+l2+.0001,(d,l1,l2)
 return a+axis*advance+unit(pole-axis*np.dot(axis,pole))*np.sqrt(max(0.,l1*l1-advance*advance))
def pose(t):
 samples={}
 first,second=34.68,36.71
 a=ease(t,first,HEEL1);b=ease(t,second,HEEL2)
 w1=sin(pi*a);w2=sin(pi*b)
 # Preload the supporting leg, carry the chassis across the feet, then arrest its travel.
 ac=ease(t,34.54,36.55);bc=ease(t,36.55,38.64)
 yaw=4.*ac+24.*bc
 preload=.20*(ease(t,34.18,34.84)-ease(t,35.36,36.41))-.19*(ease(t,36.08,36.94)-ease(t,37.48,38.53))
 def settle(contact,load):
  compression=ease(t,contact-.038,load)*(1.-ease(t,load,load+.35))
  dt=max(0.,t-load)
  return -.084*compression+.019*sin(2*pi*2.45*dt)*exp(-6.*dt)
 recoil=settle(HEEL1,LOAD1)+settle(HEEL2,LOAD2)
 z=1.58+.14*ease(t,33.6,34.41)+.050*(w1+w2)+recoil
 base=np.array([.055*ac+.28*bc+preload,-.66*ac-.78*bc,z]);root=rot(z=yaw)
 torso=root*rot(-2.2*(w1+w2)-recoil*11.,-preload*15.,2.1*sin(pi*bc))
 def world(p):return origin+base+torso.apply(p)
 def add(n,p,r=None,scale=(1,1,1)):
  rx,ry,rz=(r or R.identity()).as_euler('xyz',degrees=True)
  samples[n]=[*np.round(100*p,5),-rx,-ry,rz,*scale]
 def link(n,p,q,twist=None,scale=1.):
  frame=(twist or root)
  dv=frame.inv().apply(unit(q-p));rx=np.degrees(np.arcsin(np.clip(dv[1],-1,1)));ry=np.degrees(np.arctan2(-dv[0],-dv[2]))
  add(n,p,frame*rot(0,ry,0)*rot(rx,0,0),(scale,scale,np.linalg.norm(q-p)))
 add('Carriage',origin+base,torso)
 add('ControlSticks',origin+base,torso)
 add('Stairs',origin+np.array([2.11,0,0]))
 add('ShinGuard',world((0,0,0.)),torso)
 # Hold the canopy overhead until the seated pilot operates the close control.
 open_amount=1.-ease(t,31.80,SEALED)
 door=torso*rot(-97.*open_amount)
 pivot=world(PIVOT);add('Canopy',pivot,door);add('Telemetry',pivot,door)
 add('Pilot',world((0.,-.105,-.43)),torso*rot(z=180.))
 add('SwitchHousing',world((.229,-.459,.648)),torso)
 add('CloseSwitch',world((.229,-.459,.6564-.0049*max(0.,(press(t)-.55)/.45))),torso)
 add('CabLight',world((.22,-.73,1.22)),torso*rot(z=77))
 for sign,side in [(-1,'Port'),(1,'Starboard')]:
  # Parallel horizontal pins keep the linkage in one plane throughout the hatch stroke.
  mount_local=np.array(lower_pin(sign))
  door_point=np.array(upper_pin(sign))
  lug_local=np.array(PIVOT)+rot(-97.*open_amount).apply(door_point)
  axis=lug_local-mount_local
  span=np.linalg.norm(axis)
  assert .765<span<1.318,span
  for part,p,direction in [('HatchCylinder',mount_local,axis),('HatchRod',lug_local,-axis)]:
   pitch=np.degrees(np.arctan2(direction[1],-direction[2]))
   add(part+side,world(p),torso*rot(pitch))
  # Plant the outside foot, then bring the other foot through and turn on its landing.
  u=a if sign<0 else b
  start,heel,load=(first,HEEL1,LOAD1) if sign<0 else (second,HEEL2,LOAD2)
  push=ease(t,start-.23,start+.16)*(1.-ease(t,start+.17,start+.64))
  heelroll=ease(t,heel-.55,heel-.04)*(1.-ease(t,heel,load-.06))
  pitch=9.0*push-6.8*heelroll
  footyaw=(7 if sign<0 else 27)*u+sign*5
  fr=rot(pitch,0,footyaw);flat=rot(z=footyaw)
  # Roll about the toe lever on push-off and the heel pad on contact.
  sole=np.array([0.,-.64 if pitch>=0 else .34,-.135])
  offset=np.array([sign*.65 + (.095 if sign<0 else .60)*u,-(.12 if sign<0 else -.16)-(1.23 if sign<0 else 1.82)*u,.14+.255*sin(pi*u)**1.25])
  foot=origin+offset+flat.apply(sole)-fr.apply(sole)
  add('Foot'+side,foot,fr)
  hip=origin+base+root.apply((sign*.58,.06,-.055))
  knee=solve(hip,foot,.91,.91,root.apply(np.array([sign*.19,-1.,.12])))
  link('Thigh'+side,hip,knee);link('Shin'+side,knee,foot)
  link('Ram'+side,hip+root.apply([sign*.10,.17,-.15]),knee+root.apply([sign*.10,.13,-.26]))
  shoulder=world((sign*1.14,.055,1.32))
  # Rigid castings counterbalance the stepping leg. The wrist follows after the elbow.
  lag=sin(pi*ease(t-.10,first,HEEL1))-sin(pi*ease(t-.10,second,HEEL2))
  swing=sign*lag
  upper_q=torso*rot(4.-12.*swing,-sign*11.,0)
  lower_q=torso*rot(-22.-9.*swing,-sign*6.,0)
  elbow=shoulder+upper_q.apply((0,0,-.70))
  wrist=elbow+lower_q.apply((0,0,-.66))
  link('UpperArm'+side,shoulder,elbow);link('Gauntlet'+side,elbow,wrist)
  follow=sin(pi*ease(t-.18,first,HEEL1))-sin(pi*ease(t-.18,second,HEEL2))
  add('Hand'+side,wrist,torso*rot(-10.-sign*7.*follow,-sign*6.,sign*4.))
  begin=world((sign*.75,.45,1.27));end=elbow+root.apply([0,.17,.12])
  sag=world((sign*1.47,.85+sign*.13*(sin(pi*max(a-.09,0))-sin(pi*max(b-.1,0))),.46))
  for j in range(6):link('Hose'+side+str(j),curve(begin,sag,end,j/6),curve(begin,sag,end,(j+1)/6))
  # Target two footprints on the actual landing, always down and ahead of the chassis.
  lp=world((sign*.89,-.26,1.97))
  pan=ease(t,35.62+sign*.065,39.92+sign*.065)
  target=origin+np.array((base[0],base[1],.018))+root.apply((sign*.64-1.82+3.86*pan,-4.24-.22*(1.-pan),0.))
  delta=target-lp
  yaw_lamp=np.degrees(np.arctan2(delta[0],-delta[1]))
  down=np.degrees(np.arctan2(-delta[2],np.hypot(*delta[:2])))
  lamp=rot(down,0,yaw_lamp)
  add('Lamp'+side,lp,lamp)
  bulb=lp+lamp.apply([0,-.107,0])
  add('Beam'+side,bulb,lamp*rot(90))
  add('Spot'+side,bulb,lamp*rot(z=-90))
 return samples
if __name__=='__main__':
 frames=list(range(27*24,41*24+1))
 records={str(f):pose(f/24.) for f in frames}
 # Stance and heel strikes validated in landing coordinates.
 for key,lo,hi in [('FootPort',27,34.43),('FootStarboard',27,36.46),('FootPort',36.48,41),('FootStarboard',38.52,41)]:
  stand=np.array([r[key][:3] for f,r in records.items() if lo<=int(f)/24<=hi]);assert np.max(np.ptp(stand,axis=0))<.001
 with gzip.open(s/'Loader_motion.json.gz','wt') as f:json.dump(records,f,separators=(',',':'))
 print('Ground contact holds',len(records),len(records[str(frames[0])]))

