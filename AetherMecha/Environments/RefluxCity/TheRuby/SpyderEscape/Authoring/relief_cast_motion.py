"""Bake uninterrupted screen performances. Foot plants are in the exchange, before conversion back into each actor's rig."""
import gzip,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_cues import CIV, TROOPS, N, citizen,soldier,rounds
D=Path(__file__).resolve().parents[1]/'Source/Relief'
source=json.loads((D/'MotionReference.json').read_text())
t=np.arange(N+1)/24;M=len(t)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def norm(x):return np.linalg.norm(x,axis=-1,keepdims=True)
def unit(x):return x/np.maximum(1e-8,norm(x))
def rot_between(a,b):
 a,b=unit(a),unit(b);cross=np.cross(a,b);return R.from_quat(np.concatenate([cross,1+np.sum(a*b,axis=-1,keepdims=True)],axis=1))
def poses(role,i,who):
 guard=role=='Keeper';sk=json.loads((D/(who+'.json')).read_text());rest={k:np.array(v[2][:3]) for k,v in sk.items()};basis={k:R.from_quat(v[2][3:7]) for k,v in sk.items()}
 root=np.array([(soldier if guard else citizen)(i,s) for s in t]);dist=np.r_[0,np.cumsum(norm(np.diff(root[:,:2],axis=0)).ravel())]
 speed=np.gradient(dist)*24;active=ease(speed/(58 if guard else 165))
 if guard:
  yaw=np.full(M,180.-6+i*2);stride=56.+i*1.7;cycle=dist/stride
 else:
  st=CIV[i][3];fade=ease((t-st+.72)/.93)
  dx,dy=np.gradient(root[:,0]),np.gradient(root[:,1]);yaw=[58,-49,20,70,-54,17,30,-28,8][i]*(1-fade)-np.rad2deg(np.arctan2(dx,np.maximum(.002,dy)))*fade
  stride=143.+3.65*(i%4);cycle=dist/stride
 yawrot=R.from_euler('z',yaw[:,None],degrees=True);breath=np.sin(t*(1.82+.065*i)+i)*.5
 theta=cycle*2*np.pi;shift=np.sin(theta)*active;up=np.cos(theta*2)*active
 raw=source['guard' if guard else 'jog']['samples']
 phase=(t/8+i*.113)%1 if guard else ((cycle+.65)/3)%1
 def capture(n):
  data=np.array([s[n][:3] for s in raw]);idx=phase*32;j=np.floor(idx).astype(int);return data[j]+(data[j+1]-data[j])*(idx-j)[:,None]
 def worldoff(x,y,z):return np.column_stack(np.broadcast_arrays(np.asarray(x)+np.zeros(M),y,z))
 # A lead foot holds the deck during the companion foot's swing.
 targets={};roll={}
 for left,side in [(True,'L'),(False,'R')]:
  sg=1 if left else -1;off=.0 if left else .5;u=cycle+off;idx=np.floor(u);v=u-idx
  stance=.56
  def anchor(idx):
   mark=(idx+stance*.5-off)*stride
   # When stationary keep the available foot stance, then settle on the last reachable station.
   at=np.clip(mark,0,dist[-1]);x=np.interp(at,dist,root[:,0]);y=np.interp(at,dist,root[:,1])
   heading=np.interp(at,dist,yaw);head=R.from_euler('z',heading[:,None],degrees=True)
   width=13.1 if guard else 10.4;fore=(8 if left else -10) if guard else -3
   return np.column_stack([x,y,np.zeros(M)])+head.apply(worldoff(sg*width,fore,0))
  k=ease((v-stance)/(1-stance));w=anchor(idx)*(1-k[:,None])+anchor(idx+1)*k[:,None]
  rel=yawrot.inv().apply(w-np.column_stack([root[:,:2],np.zeros(M)]))
  idle=rest['Bip01-'+side+'-Foot'].copy();idle[0]+=sg*(4 if guard else 0);idle[1]+=(7*sg if guard else 0)
  plant=ease(dist/7.5) if guard else active
  rel=idle[None,:]*(1-plant[:,None])+rel*plant[:,None];swing=np.clip((v-stance)/(1-stance),0,1)
  rel[:,2]=idle[2]+(11 if guard else 24)*np.sin(np.pi*swing)**1.6*active
  targets[side]=rel;roll[side]=(-13*np.sin(2*np.pi*swing) if guard else -26*np.sin(2*np.pi*swing))*active
 recoil=sum(np.exp(-((t-f/24-.045)/.083)**2) for f in rounds(i)) if guard else np.zeros(M)
 ar=np.clip((t-18.65)/1.23,0,1);fear=ease(ar)*(1-ease((t-21.6)/1.8)) if guard and i==0 else np.zeros(M)
 state={};goals={};tracks={}
 needed={n for n in sk if n.startswith('Bip01') and ('Twist' not in n and 'Finger' not in n)}
 finger={n for n in sk if 'Finger' in n} if guard else set()
 for n,(par,loc,_) in sk.items():
  if n not in needed|finger:continue
  qp,op,sc=state.get(par,(R.identity(M),np.zeros((M,3)),np.ones(3)));l=np.tile(loc[:3],(M,1));local=R.from_quat(loc[3:7]);r=qp*local;keep=False
  if n=='Bip01-Pelvis':
   dd=worldoff((1.45 if guard else 2.65)*shift+.42*np.sin(t*.83+i), -2.8 if guard else 2*active,(-5.4 if guard else -3.5)-2.9*active+1.85*up+.46*breath)
   l+=qp.inv().apply(dd)/sc;keep=True
  if n in ['Bip01-Spine','Bip01-Spine1','Bip01-Spine2','Bip01-Neck','Bip01-Head']:
   w={'Bip01-Spine':.19,'Bip01-Spine1':.22,'Bip01-Spine2':.23,'Bip01-Neck':.17,'Bip01-Head':.19}[n]
   if guard:
    scan=(3.2*np.sin(.63*t+i)+8.*fear);ax=(-4+1.4*breath-recoil*1.1+5.6*fear);tilt=2.*shift
   else:
    st=CIV[i][3];look=(1 if CIV[i][1]<0 else -1)*(29*ease((t-.48-i%3*.15)/.65)*(1-ease((t-st+.19)/.91))+16*ease((t-st-1.0)/.32)*(1-ease((t-st-1.4)/.7)))
    scan=look+(8*shift if 'Spine' in n else -5*shift);ax=-13.2*active+breath*2;tilt=3.1*shift
   r=R.from_euler('xyz',worldoff(ax*w,tilt*w,scan*w),degrees=True)*r;keep=True
  if np.max(fear)>0:
   z=0.;y=0.;x=0.
   if 'InnerEyebrow' in n:z=.57
   if 'OuterEyebrow' in n:z=.26
   if 'EyeBlinkTop' in n:z=.48
   if 'BottomLip' in n or 'MouthBottom' in n:z=-.24
   if 'MouthCorner' in n:z=-.24;x=.17 if '-L' in n else -.17
   if n=='Bip01-MJaw':r=R.from_euler('x',-6.8*fear[:,None],degrees=True)*r;keep=True
   if x or z:l+=qp.inv().apply(worldoff(x*fear,y,z*fear))/sc;keep=True
  o=op+qp.apply(l*sc)
  for side in ('L','R'):
   pre='Bip01-'+side+'-';sg=1 if side=='L' else -1
   if n==pre+'Thigh' or (guard and n==pre+'UpperArm'):
    leg='Thigh' in n;mid=pre+('Calf' if leg else 'Forearm');end=pre+('Foot' if leg else 'Hand')
    a=rest[mid]-rest[n];b=rest[end]-rest[mid];ll=norm(a).item();mm=norm(b).item()
    if leg:
     target=targets[side];pole=worldoff(sg*14,62,36)
    else:
     hand=capture('hand_'+side.lower());target=hand+worldoff(.36*shift,-1.5*recoil,-7+.35*breath+.7*up);pole=capture('lowerarm_'+side.lower())+worldoff(sg*2.2,0,-3.4)
    v=unit(target-o);h=np.clip(norm(target-o),abs(ll-mm)+.01,ll+mm-.07);s=(ll*ll-mm*mm+h*h)/(2*h)
    po=pole-o;perp=unit(po-v*np.sum(v*po,axis=1)[:,None]);joint=o+v*s+np.sqrt(np.maximum(.001,ll*ll-s*s))*perp
    goals[n]=rot_between(a,joint-o)*basis[n];goals[mid]=rot_between(b,o+v*h-joint)*basis[mid]
    if not leg:
     bfinger=pre+'Finger1'
     if bfinger in rest:
      def palm_frame(forward,width):
       f=unit(forward);v=unit(width-f*np.sum(f*width,axis=-1,keepdims=True));return np.stack([f,v,np.cross(f,v)],axis=-1)
      middle=pre+'Finger2';native=palm_frame(rest[middle]-rest[end],rest[bfinger]-rest[middle]);capmid=capture('middle_01_'+side.lower());capidx=capture('index_01_'+side.lower())
      goals[end]=R.from_matrix(palm_frame(capmid-hand,capidx-capmid)@native.T)*basis[end]
   if n==pre+'Foot':goals[n]=R.from_euler('x',roll[side][:,None],degrees=True)*basis[n]
   if not guard and n in [pre+'UpperArm',pre+'Forearm',pre+'Hand']:
    item,tip,ref,ref2={'UpperArm':('UpperArm','Forearm','upperarm','lowerarm'),'Forearm':('Forearm','Hand','lowerarm','hand'),'Hand':('Hand','Finger1','hand','index_01')}[n[len(pre):]]
    restdir=rest[pre+tip]-rest[n];cap=unit(capture(ref2+'_'+side.lower())-capture(ref+'_'+side.lower()))
    idle=unit(np.array([sg*.23,.09,-1]) if item=='UpperArm' else np.array([sg*.04,.47,-1.]))
    weight=np.maximum(active,.33*ease((t-.6)/.7)*(1-ease((t-CIV[i][3])/1.3)))
    drive=-sg*np.cos(theta);weight=active
    if item=='UpperArm':sag=worldoff(sg*.16,.035+.51*drive,-.94+.06*drive)
    elif item=='Forearm':sag=worldoff(-sg*.115,.75+.16*drive,.07+.68*drive)
    else:sag=worldoff(-sg*.12,.89+.11*drive,.08+.62*drive)
    sag=unit(sag)*.87+cap*.13
    aim=idle*(1-weight[:,None])+sag*weight[:,None]
    goals[n]=rot_between(restdir,aim)*basis[n]
  if n in goals:r=goals[n];keep=True
  if n in finger:
   sg=1 if '-L-' in n else -1;r=r*basis[n].inv()*R.from_euler('y',sg*(21 if 'Finger0' in n else (29 if 'Finger1' in n else 46)),degrees=True)*basis[n];keep=True
  state[n]=r,o,sc*np.array(loc[7:])
  if keep:
   q=(qp.inv()*r).as_quat();rows=np.column_stack([l,q,np.tile(loc[7:],(M,1))]).round(6)
   tracks[n]=rows.tolist() if not np.allclose(rows,rows[0],atol=.000002) else rows[:1].tolist()
 with gzip.open(D/(role+str(i)+'.json.gz'),'wt',compresslevel=2) as f:json.dump(dict(total=M,who=who,tracks=tracks),f,separators=(',',':'))
if __name__=='__main__':
 for i,(who,*_) in enumerate(CIV):poses('Resident',i,who)
 for i in range(len(TROOPS)):poses('Keeper',i,'Keeper' if i==0 else ('Harlan','Vale','Ivo')[i%3])

