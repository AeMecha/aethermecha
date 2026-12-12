"""Bake the resident's mixer reach and Jay's interrupted repair into their native skeletons."""
from pathlib import Path
import numpy as np,json,gzip
from hand_motion import natural_hand
from scipy.spatial.transform import Rotation as R
src=Path(__file__).resolve().parents[1]/'Source'
def axis(v,deg):return R.from_rotvec(np.array(v)*np.deg2rad(deg))
def delta(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b)
 return R.from_rotvec(c/max(np.linalg.norm(c),1e-8)*np.arccos(np.clip(a@b,-1.,1.)))
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
for name,N in [('DJ',289),('DJDance',105),('Jay',217),('Toast',97)]:
 rig=json.loads((src/(('DJ' if name in ('Toast','DJDance') else name)+'_rig.json')).read_text())['bones'];tracks={};base=3 if name=='Jay' else 1
 def P(n):return np.array(rig[n][2][:3])
 for f in range(N):
  t=f/24;phase=2*np.pi*t/12;rot={};world={};pos={};loc={}
  if name=='DJDance':phase=2*np.pi*f/(N-1)
  beat=phase*8
  for n,v in rig.items():
   parent=v[0];value=v[base];local=R.from_quat(value[3:7]);l=np.array(value[:3]);w=R.from_quat(v[base+1][3:7])
   pq=world[parent] if parent in world else R.identity()
   if name=='DJDance' and n=='Bip01':
    l=l+np.array([4.8*np.sin(phase*2),1.3*np.sin(phase*4),-4.+2.5*np.cos(beat-.25)])
   pos[n]=pos[parent]+pq.apply(l*np.array(rig[parent][base+1][7:10])) if parent in world else l
   def spin(ang):return w.inv()*R.from_euler('xyz',ang,degrees=True)*w
   if name!='Jay':
    if n=='Bip01-Spine2':local=local*spin([5+1.6*np.sin(phase*2),2*np.sin(phase),3*np.cos(phase)])
    if n=='Bip01-Neck':local=local*spin([-8+3*np.sin(phase*2),1,7*np.sin(phase)])
    if n=='Bip01-Head':local=local*spin([-6+3*np.sin(phase*4-.7),1.5*np.cos(phase*2),8*np.sin(phase-.2)])
    if name=='DJDance':
     moves={'Bip01-Pelvis':[2*np.cos(beat),3*np.sin(phase*2),3.8*np.sin(phase*2-.35)],
       'Bip01-Spine2':[7+4*np.sin(beat-.40),5*np.sin(phase*2+.4),8*np.sin(phase*2+.58)],
       'Bip01-Neck':[-6+2*np.cos(beat),-2*np.sin(phase*2+.7),-3*np.sin(phase*2+.3)],
       'Bip01-Head':[-4+5*np.sin(beat-.83),3*np.cos(phase*2),5*np.sin(phase+.28)]}
     if n in moves:local=R.from_quat(value[3:7])*spin(moves[n])
    for sid,sign in [('L',1),('R',-1)]:
     pre='Bip01-'+sid+'-';up,fore,hand=[pre+s for s in ['UpperArm','Forearm','Hand']]
     if name=='DJDance' and n==pre+'Thigh':
      thigh,calf,foot=n,pre+'Calf',pre+'Foot';origin=pos[n];dest=P(foot)+np.array([sign*8,0,0])
      a=np.linalg.norm(P(calf)-P(thigh));b=np.linalg.norm(P(foot)-P(calf));direction=dest-origin
      length=min(np.linalg.norm(direction),a+b-.05);direction/=np.linalg.norm(direction)
      pole=np.array([sign*.12,1.,0]);perp=pole-direction*(pole@direction);perp/=np.linalg.norm(perp)
      along=(a*a-b*b+length*length)/(2*length);knee=origin+along*direction+np.sqrt(max(0,a*a-along*along))*perp
      for joint,child,vec in [(thigh,calf,knee-origin),(calf,foot,dest-knee)]:
       rot[joint]=delta(P(child)-P(joint),vec)*R.from_quat(rig[joint][2][3:7])
      rot[foot]=R.from_quat(rig[foot][2][3:7])
     if n==up:
      target=np.array([sign*(24+10*np.sin(phase+sign*.48)),30+5*np.cos(phase*2+sign),104+2.2*np.sin(phase*2+sign)])
      if name=='DJDance':
       if sign==1:
        reach=.5+.5*np.cos(phase-.4)
        target=np.array([26+13*np.sin(phase*2)+13*reach,25+8*np.sin(phase),108+53*reach+5*np.sin(beat-.56)])
       else:target=np.array([-25+10*np.sin(phase*2-.4),29+7*np.sin(phase*2),105+3*np.sin(beat-.41)+9*(.5-.5*np.cos(phase))])
      if name=='Toast':
       rise=smooth((t-.14)/.69)*(1-smooth((t-1.95)/1.29))
       target=np.array([sign*(32+8*rise),12+18*rise,101+(65 if sign<0 else 30)*rise+3*np.sin(4*t)*rise])
      top=pos[up];l1=np.linalg.norm(P(fore)-P(up));l2=np.linalg.norm(P(hand)-P(fore));along=target-top;d=np.linalg.norm(along);along/=d;d=min(d,l1+l2-.05)
      q=(l1*l1-l2*l2+d*d)/(2*d);pole=np.array([sign*.75,-.43,-.65]);perp=pole-along*(pole@along);perp/=np.linalg.norm(perp)
      elbow=top+q*along+np.sqrt(max(0,l1*l1-q*q))*perp
      rot[up]=delta(P(fore)-P(up),elbow-top)*R.from_quat(rig[up][2][3:7])
      rot[fore]=delta(P(hand)-P(fore),target-elbow)*R.from_quat(rig[fore][2][3:7])
      finger=pre+'Finger2';direction=np.array([sign*.15,1.,-.32])
      rot[fore],rot[hand]=natural_hand(rot[fore],R.from_quat(rig[fore][2][3:7]),R.from_quat(rig[hand][2][3:7]),P(finger)-P(hand),target-elbow,direction,sign*(9.+6.*np.sin(phase*2+sign)),26.)
     if n.startswith(pre+'Finger') and not n.startswith(pre+'Finger0'):
      digit=int(n[len(pre+'Finger')]);curl=11.+digit*2.+5.*np.sin(phase*(4 if name=='DJDance' else 2)+digit*.68+sign)
      local=local*spin([0,sign*curl,0])
     if n in rot:local=pq.inv()*rot[n]
   else:
    recoil=smooth((t-.20)/.65)*(1-.4*smooth((t-1.2)/2.5));turn=smooth((t-.28)/1.00);eye=smooth((t-.10)/.24)
    angles={'J_Bip_C_Spine':[7*recoil,1.8*recoil,-6*turn],'J_Bip_C_Chest':[9*recoil,0,-11*turn],
      'J_Bip_C_Neck':[14*turn,0,-16*turn],'J_Bip_C_Head':[10*turn,1.8*recoil,-26*turn],
      'J_Adj_R_FaceEye':[4*eye,0,-9*eye],'J_Adj_L_FaceEye':[4*eye,0,-9*eye],
      'J_Bip_R_LowerArm':[2*recoil,2*recoil,0],'J_Bip_L_LowerArm':[1.5*recoil,-2*recoil,0]}
    if n in angles:local=local*spin(angles[n])
    if n.startswith('J_Adj_') and n.endswith('FaceEye'):local=R.from_quat(v[1][3:7])
    if n=='J_Bip_C_Head' and turn:
     # Carry the gaze on a level head. Both eyes inherit their authored reference axes.
     head=pq*local;forward=np.array([.86,.44,.25]);forward/=np.linalg.norm(forward)
     right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,forward)
     goal=R.from_matrix(np.column_stack([right,forward,up]))*R.from_quat(v[2][3:7])
     local=pq.inv()*R.from_rotvec((goal*head.inv()).as_rotvec()*turn)*head
   world[n]=pq*local;loc[n]=[float(i) for i in np.r_[l,local.as_quat(),value[7:10]]]
   tracks.setdefault(n,[]).append(loc[n])
 for n,arr in list(tracks.items()):
  a=np.asarray(arr)
  if np.max(np.abs(a-a[:1]))<1e-5:tracks[n]=arr[:1]
 with gzip.open(src/(name+'_performance.json.gz'),'wt') as out:json.dump({'N':N,'tracks':tracks},out,separators=(',',':'))
