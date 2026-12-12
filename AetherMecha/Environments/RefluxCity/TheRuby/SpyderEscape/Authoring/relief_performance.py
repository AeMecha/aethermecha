"""Fit the project's captured jog to each resident's own arm and leg lengths, from a market idle into flight."""
from pathlib import Path
import math,json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_cues import CIV,ramp,travel
D=Path(__file__).resolve().parents[1]/'Source/Relief'
source=json.loads((D/'MotionReference.json').read_text())['jog'];sample=source['samples']
def direction(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);ln=np.linalg.norm(v)
 return R.from_rotvec(v*math.atan2(ln,a@b)/max(ln,.00001))
for i,(who,x,y,start,speed) in enumerate(CIV):
 skeleton=json.loads((D/(who+'.json')).read_text());pos={n:np.array(d[2][:3]) for n,d in skeleton.items()};base={n:R.from_quat(d[2][3:7]) for n,d in skeleton.items()}
 mapping={}
 for side,s in [('L','l'),('R','r')]:
  prefix='Bip01-'+side+'-'
  for a,b,c,d in [('UpperArm','Forearm','upperarm','lowerarm'),('Forearm','Hand','lowerarm','hand'),('Hand','Finger1','hand','index_01'),('Thigh','Calf','thigh','calf'),('Calf','Foot','calf','foot'),('Foot','Toe0','foot','ball')]:
   if prefix+b in pos:mapping[prefix+a]=(prefix+b,c+'_'+s,d+'_'+s)
 seq={};end=round((start+1.95)*24)+1
 # Once the initial acting is finished, repeat exactly one full jog clip at the selected rate.
 cycle=36;cut=12*math.ceil((start+.77)*2);total=cut+cycle+1
 for f in range(total):
  t=f/24;blend=ramp(t,start-.08,start+.68);q=(f-cut)/cycle+.13*i;z=(q%1)*32;j=int(z);w=z-j
  def coord(n):
   return (1-w)*np.array(sample[j][n][:3])+w*np.array(sample[j+1][n][:3])
  pelvis=coord('pelvis');rot={};world={};mods={};sg=(-1 if x<0 else 1)
  glance=sg*(40*ramp(t,.23+.16*(i%3),1.4+.15*(i%3))*(1-ramp(t,start-.12,start+.8)))
  idle=math.sin(2*t+i)
  for n,(parent,local,_) in skeleton.items():
   par=world.get(parent,R.identity());rest=R.from_quat(local[3:7]);ori=par*rest;loc=np.array(local[:3]);delta=R.identity()
   if n in mapping:
    end,src,dest=mapping[n];ref=pos[end]-pos[n];d=coord(dest)-coord(src)
    if 'Arm' in n or 'Forearm' in n:
     side=1 if '-L-' in n else -1
     tar=np.array([side*(.29 if 'Upper' in n else -.10),.14 if 'Upper' in n else .52,-1.])
     if i==0 and 'Forearm' in n:tar=np.array([-.15*side,.85,-.48])
     at=tar/np.linalg.norm(tar)*(1-blend)+blend*d/np.linalg.norm(d)
    else:at=ref/np.linalg.norm(ref)*(1-blend)+blend*d/np.linalg.norm(d)
    ori=direction(ref,at)*base[n];rest=par.inv()*ori
   elif n.startswith('Bip01-Spine') or n in ['Bip01-Neck','Bip01-Head']:
    wt={'Bip01-Spine':.13,'Bip01-Spine1':.14,'Bip01-Spine2':.17,'Bip01-Neck':.24,'Bip01-Head':.32}[n]
    delta=R.from_euler('xyz',[-(14*blend+1.6*idle*(1-blend))*wt,2.0*math.sin(q*math.tau*2)*blend*wt,glance*wt+4.6*math.sin(q*math.tau*2)*blend*wt],degrees=True)
    ori=delta*ori;rest=par.inv()*ori
   elif n=='Bip01-Pelvis':
    world_shift=np.array([pelvis[0]*.65*blend,0,(pelvis[2]-91)*blend+.4*idle*(1-blend)])
    loc+=par.inv().apply(world_shift)/np.array(skeleton[parent][2][7:10])
   world[n]=ori
   if n in mapping or n=='Bip01-Pelvis' or n.startswith('Bip01-Spine') or n in ['Bip01-Neck','Bip01-Head']:
    seq.setdefault(n,[]).append([*loc,*rest.as_quat(),*local[7:]])
 with gzip.open(D/('Shift%02d.json.gz'%i),'wt') as o:json.dump(dict(cut=cut,cycle=cycle,total=total,tracks=seq),o)

