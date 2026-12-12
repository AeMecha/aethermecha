"""Solve a supported prone performance in the original Earth Jay skeleton, in cm."""
import json, gzip
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from math import sin,pi
S=Path(__file__).resolve().parents[1]/'Source'
rig=json.loads((S/'Jay_bind.json').read_text())
world={n:np.array(v[2][:3]) for n,v in rig.items()}
rq={n:Rot.from_quat(v[2][3:7]) for n,v in rig.items()}
def unit(v):return v/max(np.linalg.norm(v),1e-9)
def rot(axis,deg):return Rot.from_rotvec(np.deg2rad(deg)*np.array(axis))
def toward(v,w):
 a,b=unit(v),unit(w); c=np.cross(a,b);return Rot.from_rotvec(unit(c)*np.arctan2(np.linalg.norm(c),a@b))
def align_frames(src, bend, dst, bend_dst):
 def frame(axis, hint):
  x=unit(axis);y=unit(hint-x*np.dot(hint,x))
  return np.column_stack([x,y,np.cross(x,y)])
 return Rot.from_matrix(frame(dst,bend_dst) @ frame(src,bend).T)
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
bones=list(rig); out={}; landmarks={}
for k in range(1801):
 t=k/24; breath=sin(t*1.22); lift=.14*ease((t-6.8)/3.2)+.86*ease((t-13.12)/3.95)
 rec=ease((t-53.74)/1.76); gaze=ease((t-53.30)/.34)
 rail=ease((t-13.1)/1.58)-.42*ease((t-18.25)/2.1)
 recognition=rec-.36*ease((t-57.1)/2.4)
 fingers=ease((t-13.70)/2.1)-.57*ease((t-17.15)/2.3)+.66*recognition
 settling=ease((t-8.82)/1.02)-.70*ease((t-10.32)/1.18)
 # His eyes find the loader, he settles onto the supporting arm, and he lifts his gaze to the city.
 curiosity=ease((t-15.02)/1.86)*(1.-ease((t-26.1)/2.82))
 awe=ease((t-56.48)/1.65)
 searching=ease((t-73.65)/1.17)
 chest_lift=1.75*curiosity+2.9*awe-.7*searching
 deform={};pos={};local={}
 def place(n,d=None,absolute=None):
  p,l,_=rig[n]; dp=deform.get(p,Rot.identity())
  if p=='None':xyz=world[n]
  else:xyz=pos[p]+dp.apply(world[n]-world[p])
  pos[n]=np.array(absolute) if absolute is not None else xyz
  deform[n]=dp if d is None else d
  q=( (deform[p]*rq[p]).inv()*deform[n]*rq[n] if p in deform else deform[n]*rq[n]).as_quat()
  off=l[:3] if absolute is None or p=='None' else ((deform[p]*rq[p]).inv().apply(pos[n]-pos[p])/np.array(rig[p][2][7:10])).tolist()
  if n in out and np.dot(q,out[n][-1][3:7])<0:q=-q
  local[n]=[*off,*q,*l[7:10]]
 def bn(part,s='C'):return 'J_Bip_'+s+'_'+part
 # A continuous ribcage arc carries the lift from pelvis to eyes.
 pelvis=rot((0,1,0),-10)*rot((1,0,0),-87)
 place('Root');place(bn('Hips'),pelvis,[0,-4,8.3+.16*breath])
 for n,pitch,roll,yaw in [
   ('Spine',-83+.7*lift,-9,1),
   ('Chest',-80+3*lift+.35*breath,-8,2),
   ('UpperChest',-75+5*lift+.4*breath+.95*recognition,-7+.8*rail,3+.9*recognition),
   ('Neck',-60+9.5*lift+1.4*recognition,-6,6+1.6*recognition),
   ('Head',-42+11*lift+3.5*recognition+.75*rail,-5.3+.65*rail,15.-4.*lift-2.7*rail+4.*recognition)]:
  if n in ('Chest','UpperChest','Neck','Head'):
   amount={'Chest':.43,'UpperChest':.75,'Neck':1.12,'Head':1.55}[n]
   pitch+=chest_lift*amount
   yaw+=amount*(3.4*curiosity+4.6*awe-6.9*searching)
   roll+=.8*curiosity+1.05*searching
  place(bn(n),rot((0,0,1),yaw)*rot((0,1,0),roll)*rot((1,0,0),pitch))
 for side,sg in [('L',1),('R',-1)]:
  a,b,h=[bn(x,side) for x in ('UpperArm','LowerArm','Hand')]
  shoulder=bn('Shoulder',side)
  chest=deform[bn('UpperChest')]
  place(shoulder,rot((0,0,1),sg*(8.+.74*rail+.46*recognition))*chest);place(a)
  # Upper-arm roll follows the bending plane. Pronation is apportioned along the forearm.
  upper=world[b]-world[a];fore=world[h]-world[b]
  # Solve the elbow from a fixed hand contact and an outside pole. Chest
  # breathing can rotate the shoulder without dragging the wrist over the cloud.
  target=np.array([-3.56,67.96,12.25]) if sg==1 else np.array([-27.83,74.0,6.00])
  target+=np.array([sg*.09*fingers,.14*fingers,.07*recognition])
  pole=np.array([18.28,56.9,8.15]) if sg==1 else np.array([-32.55,49.51,6.79])
  axis=unit(target-pos[a]);reach=np.linalg.norm(target-pos[a])
  lu=np.linalg.norm(upper);lf=np.linalg.norm(fore)
  advance=(lu*lu-lf*lf+reach*reach)/(2*reach)
  height=np.sqrt(max(.0001,lu*lu-advance*advance))
  side_axis=unit(pole-pos[a]-axis*np.dot(pole-pos[a],axis))
  elbow=pos[a]+advance*axis+height*side_axis
  wrist_dir=unit(target-elbow)
  upper_rot=align_frames(upper,np.array([0.,1.,0.]),elbow-pos[a],wrist_dir)
  place(a,upper_rot);place(b)
  neutral=toward(upper_rot.apply(fore),wrist_dir)*upper_rot
  palm=align_frames(fore,np.array([0.,0.,1.]),wrist_dir,np.array([sg*.09,0,1.]))
  twist=(palm*neutral.inv()).as_rotvec()
  place(b,Rot.from_rotvec(twist*.82)*neutral);place(h)
  # Fingers continue the line of the radius, with a small release at the wrist.
  place(h,rot((-wrist_dir[1],wrist_dir[0],0),1.7+.80*fingers+.9*settling*(1. if sg>0 else .2))*palm)
  a,b,h=[bn(x,side) for x in ('UpperLeg','LowerLeg','Foot')]
  thigh=np.array([sg*(.31 if sg==1 else .09),-.99,-.06])
  calf=np.array([-.10 if sg==1 else -.06,-1.,.08 if sg==1 else .023])
  for n,child,direction in [(a,b,thigh),(b,h,calf)]:
   place(n,toward(pelvis.apply(world[child]-world[n]),direction)*pelvis)
  place(h,rot((0,0,1),sg*(12 if sg==1 else 5))*rot((1,0,0),-127 if sg==1 else -133))
 for n in bones:
  if n in local:continue
  if n.startswith('J_Adj_') and 'FaceEye' in n:
   # The two eyes track a common distant target. The eyes turn before the head at both cues.
   first=ease((t-12.70)/.46)
   glance=first-.40*ease((t-18.)/.6)
   place(n,deform[rig[n][0]]*rot((1,0,0),-3.4-2.4*lift-1.1*glance+.85*gaze+3.8*ease((t-56.13)/.51)-2.2*searching)*rot((0,0,1),-3.0*glance+5.2*gaze-2.65*rec+2.9*ease((t-14.68)/.52)*(1.-ease((t-18.3)/1.43))+3.2*ease((t-55.94)/.55)-5.9*searching))
  elif n.startswith('J_Bip_') and any(w in n for w in ['Index','Middle','Ring','Little']) and not n.endswith('end'):
   finger=next(f for f in ['Index','Middle','Ring','Little'] if f in n);j=int(n[-1])-1
   bend={'Index':(3.0,5.8,4.),'Middle':(6.2,9.2,6.),'Ring':(9.5,13.,7.5),'Little':(12.,14.,7.7)}[finger][j]
   settle=2.0*curiosity-2.1*awe+(1.6,2.2,3.5,4.2)[['Index','Middle','Ring','Little'].index(finger)]*fingers
   sg=1 if '_L_' in n else -1
   place(n,deform[rig[n][0]]*rot((0,1,0),sg*(bend+settle+(1. if sg>0 else .28)*{'Index':4.8,'Middle':6.2,'Ring':7.2,'Little':8.5}[finger]*(.75+.22*j)*(ease((t-8.82-.10*j)/1.02)-.70*ease((t-10.32-.11*j)/1.18)))*(.78 if sg>0 else 1.)))
  elif 'Thumb' in n and not n.endswith('end'):
   sg=1 if '_L_' in n else -1
   place(n,deform[rig[n][0]]*rot((0,1,0),sg*(3.+fingers))*rot((0,0,1),sg*(-2.1+.45*fingers)))
  elif 'Hair' in n and rig[n][0] in deform:
   depth=2 if 'Hair' in rig[n][0] else 1;group=bones.index(n);delay=.13+.025*(group%4)+.10*depth
   def turn(q):return 3.4*ease((q-7.4)/9.3)-2.3*ease((q-13.1)/1.58)+4.*ease((q-53.74)/1.76)
   lag=(turn(t-delay)-turn(t))*(1.10+.10*(group%5))
   breeze=(.32+.38*ease((t-9.8)/2.8))*(.64*sin(.58*t+group*.25)+.36*sin(1.06*t+group*.22))
   place(n,rot((0,0,1),lag+depth*.58*breeze)*rot((1,0,0),depth*(.37*breeze-.51*lag))*deform[rig[n][0]])
  else:place(n)
 for n,xf in local.items():
  if n=='Root' or n.startswith('J_Bip_') and not n.endswith('end') or 'FaceEye' in n or 'Hair' in n:out.setdefault(n,[]).append(xf)
 if k%24==0:
  landmarks[int(t)]={n:pos[n].round(3).tolist() for n in ['J_Adj_L_FaceEye','J_Adj_R_FaceEye',bn('Head'),bn('Hand','R'),bn('Hand','L'),bn('Foot','R'),bn('Foot','L'),bn('LowerArm','R'),bn('LowerArm','L'),bn('UpperArm','L'),bn('Index1','L'),bn('Middle1','L'),bn('Middle3','L'),bn('LowerLeg','R')]}
with gzip.open(S/'Jay_opening_motion.json.gz','wt',compresslevel=4) as f:json.dump(out,f,separators=(',',':'))
(S/'Jay_landmarks.json').write_text(json.dumps(landmarks))
print(landmarks[0],landmarks[20])

