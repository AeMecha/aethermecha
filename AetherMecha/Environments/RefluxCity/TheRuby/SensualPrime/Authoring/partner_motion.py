"""Author the partners' call and response in each dancer's native rest axes."""
import json,gzip,math
from hand_motion import natural_hand
from duet_steps import STEPS,phrase,hand_phrase,foot_phrase
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from math import sin,cos,pi
S=Path(__file__).resolve().parents[1]/'Source'
rigs=json.loads((S/'partner_rigs.json').read_text())
def unit(v):return v/max(1e-10,np.linalg.norm(v))
def align(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);return Rot.from_rotvec(unit(v)*math.acos(np.clip(a@b,-1,1)))
def bake(key,role,style=None):
 b=rigs[key]['bones'];house=key=='House'
 face=1 if house else -1
 canonical=np.diag([face,face,1.]);rows={};reach=-1e4;radius=0.
 def rest(n):return np.array(b[n][2][:3])
 def worldref(n):return Rot.from_quat(b[n][2][3:7])
 def anatomy(s,n):
  if not house:return 'J_Bip_'+s+'_'+n
  t={'UpperLeg':'Thigh','LowerLeg':'Calf','LowerArm':'Forearm','Index1':'Finger1','Middle1':'Finger2','Toes':'Toe0'}.get(n,n)
  return 'Bip01-'+s+'-'+t
 hips='Bip01-Pelvis' if house else 'J_Bip_C_Hips'
 spine='Bip01-Spine' if house else 'J_Bip_C_Spine';chest='Bip01-Spine2' if house else 'J_Bip_C_Chest'
 neck='Bip01-Neck' if house else 'J_Bip_C_Neck';head='Bip01-Head' if house else 'J_Bip_C_Head'
 pelvis=rest(hips);scale=rest(head)[2]/150;N=209
 for f in range(N):
  phase=2*pi*f/(N-1);step=phase*8
  mirror=1 if role!='Echo' else -1
  sway=step*.5+(.26 if role=='Echo' else 0);roll=step*.5+.18
  shift=canonical@np.array([mirror*5.1*sin(sway),2.75*sin(2*sway+.2),-4.7+1.55*cos(step+.2)])*scale
  ang={hips:[3.8*cos(roll),mirror*5.6*sin(sway),mirror*7*sin(2*sway+.18)],
       spine:[4.8*sin(roll-.32),-mirror*4.9*sin(sway-.17),-mirror*3.2*sin(2*sway-.2)],
       chest:[4.8*sin(roll-.92),-mirror*4.5*sin(sway-.53),-mirror*6.6*sin(2*sway-.55)],
       neck:[-2.-2.5*sin(roll-1.),mirror*2.7*sin(sway-.7),mirror*2.8*sin(2*sway-.72)],
       head:[1.8*cos(step-.6),mirror*1.4*sin(sway-.48),mirror*2.*sin(phase*2-.1)]}
  if style:
   offset,pelvic,thoracic=phrase(style,phase,role=='Echo')
   shift=canonical@np.array(offset)*scale;ang[hips]=pelvic;ang[chest]=thoracic
   ang[spine]=[.45*thoracic[0],-.30*pelvic[1],-.30*pelvic[2]]
   ang[neck]=[-2.6-.30*thoracic[0],-.30*thoracic[1],-.32*thoracic[2]]
   ang[head]=[-.22*thoracic[0],.88*cos(phase*4),1.5*sin(phase*2-.65)]
  rotations={};world={};pos={}
  def ik(top,mid,end,target,pole,tipdir=None):
   a=pos[top];l1=np.linalg.norm(rest(mid)-rest(top));l2=np.linalg.norm(rest(end)-rest(mid))
   direction=unit(target-a);length=np.clip(np.linalg.norm(target-a),abs(l1-l2)+.01,l1+l2-.05)
   target=a+direction*length;d=(l1*l1-l2*l2+length*length)/(2*length)
   joint=a+d*direction+math.sqrt(max(0,l1*l1-d*d))*unit(pole-direction*(pole@direction))
   for n,child,v in [(top,mid,joint-a),(mid,end,target-joint)]:rotations[n]=align(rest(child)-rest(n),v)*worldref(n)
   if tipdir is None:rotations[end]=worldref(end)
   else:
    finger=anatomy('L' if 'L_' in end or '-L-' in end else 'R','Middle1')
    rotations[mid],rotations[end]=natural_hand(rotations[mid],worldref(mid),worldref(end),rest(finger)-rest(end),
                                              target-joint,tipdir,sign*(11+9*sin(phase*2+sign)),19.)
  for n,v in b.items():
   parent,ref,wref=v;l=np.array(ref[:3]);local=Rot.from_quat(ref[3:7]);par=world.get(parent,Rot.identity())
   ps=np.array(b[parent][2][7:10]) if parent in world else np.ones(3)
   if n==hips:l=l+par.inv().apply(shift)/ps
   pos[n]=(pos[parent]+par.apply(l*ps)) if parent in world else l
   if n in ang:
    q=Rot.from_euler('xyz',canonical@ang[n],degrees=True);refq=worldref(n);local=local*refq.inv()*q*refq
   for side,sign in [('L',1),('R',-1)]:
    thigh,calf,foot=[anatomy(side,j) for j in ('UpperLeg','LowerLeg','Foot')]
    up,fore,hand=[anatomy(side,j) for j in ('UpperArm','LowerArm','Hand')]
    if n==thigh:
     tap=max(0,sign*mirror*sin(sway))**3
     target=rest(foot)+canonical@np.array([sign*(6.+1.5*tap),sign*4+2*tap,1.45*tap])*scale
     if style:target=rest(foot)+canonical@np.array(foot_phrase(style,phase,sign,role=='Echo'))*scale
     ik(thigh,calf,foot,target,canonical@np.array([sign*.10,1.,0.]))
    if n==up:
     limb=sign*mirror
     rise=.5+.5*sin(phase*2+.9*limb+(.7 if role=='Echo' else 0))
     x=sign*(24+6*sin(sway+.5*limb)+6*rise);y=16+12*rise+3*cos(step-.4)
     z=4+(28 if role=='Call' else 37)*rise+4*sin(roll-.5);pole=[sign*.85,-.20,-.67+.36*rise]
     tip=[-sign*.24,.37,-.68+.90*rise]
     if style:x,y,z,pole,tip=hand_phrase(style,phase,sign,role=='Echo')
     target=pelvis+shift*.64+canonical@np.array([x,y,z])*scale
     ik(up,fore,hand,target,canonical@pole,canonical@tip)
    isfinger=(n.startswith('J_Bip_'+side+'_') and any(w in n for w in ['Index','Middle','Ring','Little'])) or n.startswith('Bip01-'+side+'-Finger') and 'Finger0' not in n
    if isfinger:
     deg=14.+3.*sin(phase*2+sign)
     local=local*worldref(n).inv()*Rot.from_rotvec(canonical@np.array([0,sign*np.deg2rad(deg),0]))*worldref(n)
   if n in rotations:local=par.inv()*rotations[n]
   world[n]=par*local
   if any(t in n for t in ('Head','Hand','Arm','Finger','Index','Middle','Ring','Thumb','Foot','Calf','LowerLeg','Little','Chest','Spine','Knee','Toe','Hips')):reach=max(reach,face*pos[n][1])
   if any(t in n for t in ('Hand','Finger','Index','Middle','Little','Thumb','Foot','Forearm','LowerArm','Ring','Toe')):radius=max(radius,float(np.hypot(pos[n][0],pos[n][1])))
   rows.setdefault(n,[]).append([*l,*local.as_quat(),*ref[7:10]])
 for n,arr in list(rows.items()):
  if np.max(np.abs(np.array(arr)-arr[0]))<1e-5:rows[n]=arr[:1]
 out='A_Partner_'+(style+'_' if style else '')+key+'_'+role
 with gzip.open(S/(out+'.json.gz'),'wt') as w:json.dump({'N':N,'sk':rigs[key]['sk'],'reach':float(reach),'tracks':rows},w,separators=(',',':'))
 return out,round(reach+.25,2),round(radius+5.,2)
if __name__=='__main__':
 import sys
 from concurrent.futures import ProcessPoolExecutor
 from itertools import product
 styles=STEPS if '--variations' in sys.argv else [None]
 jobs=list(product([rig for rig in rigs if rig!='Lhaeira'],['Call','Echo'],styles))
 import multiprocessing
 with ProcessPoolExecutor(max_workers=8,mp_context=multiprocessing.get_context('fork')) as pool:
  futures=[pool.submit(bake,*job) for job in jobs]
  results=[f.result() for f in futures]
 if '--variations' in sys.argv:
  (S/'duet_envelopes.json').write_text(json.dumps({n:{'front':v,'radius':r} for n,v,r in results},indent=2))
 else:(S/'reach.json').write_text(json.dumps({n:v for n,v,_ in results},indent=2))
