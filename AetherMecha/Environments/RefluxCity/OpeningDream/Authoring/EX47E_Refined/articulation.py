"""Refit the established foot contacts and lamp targets to longer links, without retiming any cue."""
import numpy as np,sys,json,gzip
from pathlib import Path
from scipy.spatial.transform import Rotation as R
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d.parent))
from walker_motion import pose,solve,unit,rot,origin,ease
rows={};old={};e=0
for f in range(648,985):
 t=f/24.;o=pose(t);p={n:list(a) for n,a in o.items()}
 def point(n):return np.array(o[n][:3])*.01
 def orient(n):
  a=o[n];return rot(-a[3],-a[4],a[5])
 def setpart(n,at,r=None,scale=None):
  p[n][:3]=list(np.round(at*100,5))
  if r is not None:
   rx,ry,rz=r.as_euler('xyz',degrees=True);p[n][3:6]=[-rx,-ry,rz]
  if scale is not None:p[n][6:]=scale
 def link(n,a,b,frame):
  v=frame.inv().apply(unit(b-a));x=np.degrees(np.arcsin(np.clip(v[1],-1,1)));y=np.degrees(np.arctan2(-v[0],-v[2]))
  setpart(n,a,frame*rot(0,y,0)*rot(x),[1,1,np.linalg.norm(b-a)])
 lift=np.array([0,0,.465]);car=point('Carriage')+lift;torso=orient('Carriage')
 heading=o['FootPort'][5] # cab yaw includes lean; derive the animated pelvic yaw from the same source.
 heading=4.*ease(t,34.54,36.55)+24.*ease(t,36.55,38.64);root=rot(z=heading)
 for n in p:
  if n!='Stairs' and not n.startswith('Foot'):setpart(n,point(n)+lift)
 for sig,side in [(-1,'Port'),(1,'Starboard')]:
  hip=car+root.apply((sig*.595,.06,-.085));foot=point('Foot'+side)
  knee=solve(hip,foot,1.035,1.34,root.apply(np.array([sig*.14,-1.,.13])))
  link('Thigh'+side,hip,knee,root);link('Shin'+side,knee,foot,root)
  link('Ram'+side,hip+root.apply([sig*.105,.16,-.16]),knee+root.apply([sig*.105,.13,-.32]),root)
  shoulder=car+torso.apply([sig*1.054,.055,1.285]);qa=orient('UpperArm'+side)*rot(y=sig*3.0);qb=orient('Gauntlet'+side)*rot(y=sig*3.0)
  elbow=shoulder+qa.apply([0,0,-.770]);wrist=elbow+qb.apply([0,0,-.744])
  link('UpperArm'+side,shoulder,elbow,torso);link('Gauntlet'+side,elbow,wrist,torso)
  setpart('Hand'+side,wrist,orient('Hand'+side)*rot(z=sig*19.),[1.20,1.20,1.20])
  lamp='Lamp'+side;sp='Spot'+side;lp=car+torso.apply((sig*.932,-.31,1.715))
  oldray=orient(sp).apply([1.,0,0]);target=point(sp)+oldray*((origin[2]+.018-point(sp)[2])/oldray[2])
  v=target-lp;yaw=np.degrees(np.arctan2(v[0],-v[1]));tilt=np.degrees(np.arctan2(-v[2],np.hypot(*v[:2])))
  q=rot(tilt,0,yaw);optical=lp+q.apply([0,-.139,0])
  setpart(lamp,lp,q);setpart('Beam'+side,optical,q*rot(90));setpart(sp,optical,q*rot(z=-90))
  p['Gimbal'+side]=list(p[lamp]);p['Gimbal'+side][3:5]=[0.,0.]
  # Reuse the slack cable's bight but terminate it at the new elbow clevis.
  from walker_motion import curve
  start=car+torso.apply([sig*.73,.415,1.235]);end=elbow+root.apply([0,.13,.10])
  sag=car+torso.apply([sig*1.47,.59,.38])
  for j in range(6):link('Hose'+side+str(j),curve(start,sag,end,j/6),curve(start,sag,end,(j+1)/6),root)
  assert np.allclose(p['Foot'+side],o['Foot'+side])
 rows[str(f)]=p
out=d.parents[1]/'Source/EX47E_Refined'
with gzip.open(out/'Articulation.json.gz','wt') as s:json.dump(rows,s,separators=(',',':'),default=float)
print('337 poses; all four stance intervals unchanged')
