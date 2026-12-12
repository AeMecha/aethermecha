"""Synchronize the two hands and the photographed prop to one performance target."""
import json,numpy as np
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import rig,data,make,fk,weighted,rotate,ik,gate,mix,axes,D,save
from relief_cues import REVERSE_REPORTS
def build():
 sk=rig('ShiftWatch');src=data('VR_Watch0')['tracks'];tr=make(sk,src,721);fr=np.arange(721);w=gate(fr,199,205)*(1-gate(fr,235,241))
 hit=sum(np.where(fr>=f,np.exp(-np.maximum(0,fr-f)/1.65),0)*h for f,h in zip(REVERSE_REPORTS,[1,.67,.91,.79,1,.70]))
 breath=np.sin(fr*.11);rot=R.from_euler('xyz',np.c_[1.35*hit+.20*breath,.17*breath,-3.6+.24*np.cos(fr*.071)],degrees=True)
 base=np.c_[-9.2+.15*breath,18.4-1.55*hit,145+.25*breath+.65*hit]
 for seg,gain in [('C_Chest',1.),('C_UpperChest',.75),('C_Neck',-.48),('C_Head',-.45)]:
  rotate(sk,tr,'J_Bip_'+seg,(1,0,0),gain*hit*w)
 rotate(sk,tr,'J_Bip_C_Head',(0,0,1),(-3.8+.3*breath)*w)
 for side,long,rad,pad,pole in [('R',[-.015,.971,.239],[.08,-.13,.988],[-2.2,.2,-6.0],[-22,-5,-29]),('L',[-.83,.47,.29],[-.18,.30,.94],[.15,36.3,-2.7],[22,7,-26])]:
  pfx='J_Bip_'+side+'_';hand=pfx+'Hand';mid=pfx+'Middle1';idx=pfx+'Index1';lit=pfx+'Little1'
  for d,digit in enumerate(('Index','Middle','Ring','Little','Thumb')):
   for j in (1,2,3):
    k=pfx+digit+str(j)
    if k not in sk:continue
    deg=([21,43,29] if side=='R' else [25,34,23])[j-1]+d*2
    if digit=='Index' and side=='R':deg=[5,28,17][j-1]
    if digit=='Thumb':deg=[19,24,13][j-1]
    ax=[0,-1 if side=='R' else 1,0] if digit!='Thumb' else [0,-.55 if side=='R' else .55,.835 if side=='R' else -.835]
    vec=R.from_quat(sk[k][2][3:7]).inv().apply(ax)
    local=R.from_quat(sk[k][1][3:7])*R.from_rotvec(np.deg2rad(deg+.9*hit)[:,None]*vec)
    tr[k][:,3:7]=mix(tr[k][:,3:7],local.as_quat(),w)
  p,q=fk(sk,tr,[mid,idx,lit]);initial=axes(p[mid]-p[hand],p[idx]-p[lit]);fit=json.loads((D/'LineGloveFit.json').read_text())[side];palmturn=R.from_euler('xyz',fit[3:],degrees=True)
  desired=axes(rot.apply(palmturn.apply(long)),rot.apply(palmturn.apply(rad)))
  delta=R.from_matrix(desired@initial.transpose(0,2,1));offsets=D/'PropPadOffsets.json';clearance=np.array(json.loads(offsets.read_text())[side]) if offsets.exists() else np.zeros_like(base)
  anchor=base+rot.apply(np.array(pad)+fit[:3]+clearance);target=anchor-delta.apply(p[mid]-p[hand])
  ik(sk,tr,side,target,np.array(pole),w);weighted(sk,tr,hand,delta*q[hand],w)
  check,_=fk(sk,tr,[mid]);error=np.linalg.norm(check[mid]-anchor,axis=1)[206:235];print(side,'knuckle registration cm',error.max());assert error.max()<.2
 out={k:v for k,v in tr.items() if k in src or k.startswith(('J_Bip_R_','J_Bip_L_'))};save('LineInsert',out)
 (D/'LineProp.json').write_text(json.dumps([list(p)+list(q) for p,q in zip(base.tolist(),rot.as_quat().tolist())]))
if __name__=='__main__':build()
