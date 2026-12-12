"""Native-rig pickups for the Lock Nine fall, refuge ensemble and remembered sleeve."""
import gzip,json
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_vroid_motion import D,ease,mix,unit,toward,axes
from relief_cues import soldier
from relief_crowd_roles import miner_rig
from relief_vroid_cast import RESIDENT

def data(name):
 with gzip.open(D/(name+'.json.gz'),'rt') as src:return json.load(src)
def save(name,tracks):
 out={n:np.round(rows if not np.allclose(rows,rows[0],atol=1e-7) else rows[:1],7).tolist() for n,rows in tracks.items()}
 with gzip.open(D/(name+'.json.gz'),'wt',compresslevel=3) as dst:json.dump(out,dst,separators=(',',':'))
def rig(name):return json.loads((D/('VR_'+name+'.json')).read_text())
def spread(rows,n):return np.broadcast_to(np.asarray(rows,float),(n,10)).copy()
def make(sk,src,n):return {b:spread(src.get(b,row[1]),n) for b,row in sk.items()}
def fk(sk,tr,bones):
 needed=set()
 for b in bones:
  while b in sk and b not in needed:needed.add(b);b=sk[b][0]
 p={};q={};scale={}
 for b,(par,*_) in sk.items():
  if b not in needed:continue
  v=tr[b];pq=q.get(par,R.identity());s=scale.get(par,1.)
  p[b]=p.get(par,0.)+pq.apply(v[:,:3]*s);q[b]=pq*R.from_quat(v[:,3:7]);scale[b]=s*v[:,7:]
 return p,q
def rotate(sk,tr,b,axis,degrees):
 _,q=fk(sk,tr,[b]);par=sk[b][0];delta=R.from_rotvec(np.deg2rad(degrees)[:,None]*np.array(axis))
 tr[b][:,3:7]=(q.get(par,R.identity()).inv()*delta*q[b]).as_quat()
def weighted(sk,tr,b,desired,w):
 _,q=fk(sk,tr,[b]);tar=q.get(sk[b][0],R.identity()).inv()*desired
 tr[b][:,3:7]=mix(tr[b][:,3:7],tar.as_quat(),w)
def gate(f,a,b):return ease((f-a)/(b-a))
def ik(sk,tr,side,goal,pole,w):
 names=['J_Bip_'+side+'_'+k for k in ('UpperArm','LowerArm','Hand')]
 arm,el,hand=names;p,q=fk(sk,tr,names);a,b,h=(p[n] for n in names)
 dest=h+(goal-h)*w[:,None];axis=unit(dest-a)
 l=np.linalg.norm(b-a,axis=1);m=np.linalg.norm(h-b,axis=1)
 dist=np.clip(np.linalg.norm(dest-a,axis=1),abs(l-m)+.01,l+m-.03)
 along=(dist**2+l*l-m*m)/(2*dist);base=b-a
 pole=unit(pole-axis*(axis*pole).sum(axis=1)[:,None]);orig=unit(base-axis*(axis*base).sum(axis=1)[:,None])
 normal=unit(orig*(1-w[:,None])+pole*w[:,None]);j=a+along[:,None]*axis+np.sqrt(np.maximum(0,l*l-along*along))[:,None]*normal
 weighted(sk,tr,arm,toward(b-a,j-a)*q[arm],np.ones(len(w)));p,q=fk(sk,tr,names)
 weighted(sk,tr,el,toward(p[hand]-p[el],a+dist[:,None]*axis-p[el])*q[el],np.ones(len(w)))
def sleeve():
 sk=rig('Sample3');tr=make(sk,data('RefugeBase'),361);f=np.arange(361)+720;reach=gate(f,961,1016);settle=gate(f,1019,1052)
 changes=[]
 for b,axis,d in [('C_Chest',(0,0,1),-7),('C_Neck',(1,0,0),-6),('C_Head',(1,0,0),-7),('C_Head',(0,0,1),-9),('L_Shoulder',(1,0,0),-4),('R_Shoulder',(0,0,1),-7)]:
  b='J_Bip_'+b;rotate(sk,tr,b,axis,d*gate(f,947,1004));changes.append(b)
 lu,le,lh=['J_Bip_L_'+b for b in ('UpperArm','LowerArm','Hand')]
 p,_=fk(sk,tr,[lh]);ik(sk,tr,'L',p[lh]+[2,15,3],np.array([13,4,-30]),reach*.85)
 # The hand that dropped in the first shutter shot is still clenched. Unfold
 # each finger during the reach; leave a slight stagger and flex at the tips.
 for finger_index,digit in enumerate(('Index','Middle','Ring','Little','Thumb')):
  for j in range(1,4):
   b='J_Bip_R_'+digit+str(j)
   if b not in sk:continue
   q0=tr[b][:,3:7].copy();flat=np.broadcast_to(sk[b][1][3:7],q0.shape)
   release=gate(f,963+finger_index*1.5,1000+finger_index*2)
   amount=(.80 if digit=='Thumb' else .90-.035*finger_index)*release
   tr[b][:,3:7]=mix(q0,flat,amount);changes.append(b)
 arm,el,hand,idx,lit,mid=['J_Bip_R_'+b for b in ('UpperArm','LowerArm','Hand','Index1','Little1','Middle2')]
 p,q=fk(sk,tr,[le,lh,idx,lit,mid,hand]);palm=axes(p[mid]-p[hand],p[idx]-p[lit])
 direction=np.broadcast_to([.91,-.19,-.36],p[hand].shape);across=np.broadcast_to([.33,.30,.86],direction.shape)
 rot=R.from_matrix(axes(direction,across)@palm.transpose(0,2,1));target_q=rot*q[hand]
 # Finger pad rides the camera-facing side of the sleeve, below the keeper's contact.
 spot=p[le]+.12*(p[lh]-p[le])+np.column_stack([4.56+.45*(1-settle)-.28*settle,6.17+.60*(1-settle)-.33*settle,-.55*settle])
 goal=spot-rot.apply(p[mid]-p[hand]);goal[:,1]+=11*np.pi*np.sinc(reach)
 passage=np.exp(-((f-1006)/9.5)**2)
 goal[:,0]+=2.2*passage;goal[:,1]+=3.4*passage
 goal[:,2]+=1.5*np.pi*np.sinc(reach)
 ik(sk,tr,'R',goal,np.array([-22,9,-31]),reach)
 weighted(sk,tr,hand,target_q,reach)
 changes += [lu,le,arm,el,hand]
 final,_=fk(sk,tr,[mid,le]);print('Sleeve contact at 42.5s, pad / sleeve cm:',final[mid][300].round(1),spot[300].round(1),flush=True)
 save('RefugeSleeve',{k:tr[k] for k in changes})
def keeper():
 sk=rig('ShiftWatch');base=data('VR_Watch1')['tracks'];base.update(data('VR_GuideOverlay'))
 f=np.arange(721);tr=make(sk,base,721)
 # The captured impact still starts against the rail. Reach the water 15 frames
 # earlier and spend those frames resisting on the floor.
 # Avoid playing the fall backwards when we converge with the original visor close-up.
 src=np.interp(f,[0,571,574,579,584,588,599,605,720],[0,571,576,589,601,603,604,605,720])
 lo=src.astype(int);hi=np.minimum(lo+1,720);t=src-lo
 for b in tr:
  v=tr[b];tr[b]=v[lo]*(1-t[:,None])+v[hi]*t[:,None];tr[b][:,3:7]=mix(v[lo,3:7],v[hi,3:7],t)
 w=gate(f,574,584)*(1-gate(f,599,605));first=gate(f,578,587)*(1-gate(f,588,595));second=gate(f,590,597)*(1-gate(f,598,605))
 hips='J_Bip_C_Hips';p,q=fk(sk,tr,[hips]);flat=R.from_euler('zx',[16,90],degrees=True)*R.from_quat(sk[hips][2][3:7])
 weighted(sk,tr,hips,flat,w)
 changes=[('C_Chest',(0,1,0),8*first-7*second),('L_UpperArm',(1,0,0),18*first-9*second),('L_LowerArm',(0,1,0),-22*first+11*second),('R_UpperArm',(0,1,0),-18*second+8*first),('R_LowerArm',(1,0,0),-18*first+10*second),('R_UpperLeg',(1,0,0),16*first-5*second),('R_LowerLeg',(1,0,0),-30*first),('L_UpperLeg',(1,0,0),15*second),('L_LowerLeg',(1,0,0),-26*second)]
 for b,axis,d in changes:rotate(sk,tr,'J_Bip_'+b,axis,d*w)
 head='J_Bip_C_Head';_,q=fk(sk,tr,[head]);look=R.from_euler('z',(-5*first+4*second)[:,None],degrees=True)*R.from_euler('x',87,degrees=True)*R.from_quat(sk[head][2][3:7]);weighted(sk,tr,head,look,w)
 markers={'chest':'J_Bip_C_UpperChest','head':head,'eye':'J_Adj_L_FaceEye','shoulder':'J_Bip_R_UpperArm','palm':'J_Bip_R_Hand','hip':hips,'heel':'J_Bip_L_Foot'}
 clearance={head:11,hips:12,'J_Bip_C_Chest':12,**{'J_Bip_'+s+'_'+b:z for s in 'LR' for b,z in [('Foot',6),('Hand',3),('LowerLeg',5),('LowerArm',4)]}}
 p,q=fk(sk,tr,[*markers.values(),*clearance]);root=next(iter(sk));dz=np.maximum(0,-np.min([p[b][:,2]-z for b,z in clearance.items()],axis=0))*w
 tr[root][:,2]+=dz;p,q=fk(sk,tr,[*markers.values()]);world=np.array([soldier(1,v/24) for v in f]);yaw=R.from_euler('z',176,degrees=True)
 marks={k:(world+yaw.apply(p[b])).round(2).tolist() for k,b in markers.items()}
 (D/'StruggleMarks.json').write_text(json.dumps(marks,separators=(',',':')))
 keys=set(base)|{root};save('KeeperStruggle',{k:tr[k] for k in keys})
 facing=(q[head][588]*R.from_quat(sk[head][2][3:7]).inv()).apply([0,1,0]);print('Keeper at 1:05, head cm / facial normal:',p[head][588].round(1),facing.round(2),flush=True)
def visor_hand():
 sk=rig('ShiftWatch');src=data('VR_Watch1')['tracks'];src.update(data('VR_GuideOverlay'));src.update(data('KeeperStruggle'))
 tr=make(sk,src,721);f=np.arange(721);w=gate(f,577,586)*(1-gate(f,601,611))
 lh='J_Bip_L_Hand';p,_=fk(sk,tr,[lh]);g=p[lh]+np.array([19.5,3.5,-1.8])
 ik(sk,tr,'L',g,[32.,2.,17.],w)
 save('VisorHand',{b:tr[b] for b in ('J_Bip_L_UpperArm','J_Bip_L_LowerArm')})
def refuge(i):
 miner=i!=8;sk,back=miner_rig() if miner else (rig(RESIDENT[i]),{});source=data(('VR_Shift' if miner else 'VR_Resident')+str(i))['tracks']
 start=720 if i==8 else 588;f=np.arange(start,1081);loop=make(sk,{b:np.asarray(source[back.get(b,b)])[min(start,len(source[back.get(b,b)])-1)] for b in sk if back.get(b,b) in source},len(f))
 if i==8:
  # She is the final runner through the door. Transfer onto the lead foot,
  # then bring the trailing boot underneath her before she checks the others.
  for b in sk:
   if b not in source or not any(k in b for k in ('Hips','Spine','Chest','UpperLeg','LowerLeg','Foot','ToeBase')):continue
   planted=np.asarray(source[b])[0];leg=b.startswith('J_Bip_R_')
   blend=gate(f,729 if leg else 722,774 if leg else 753)
   loop[b][:,:3]+=(planted[:3]-loop[b][:,:3])*blend[:,None]
   loop[b][:,3:7]=mix(loop[b][:,3:7],np.broadcast_to(planted[3:7],loop[b][:,3:7].shape),blend)
  glance=gate(f,771,829)*(1-.15*gate(f,957,1006))
  for bone,angle in [('C_Chest',18),('C_Neck',18),('C_Head',22)]:
   rotate(sk,loop,'J_Bip_'+bone,(0,0,1),angle*glance)
 first=gate(f,start,start+33+i%5*3);alarm=gate(f,904+i%8,922+i%11)*(1-.86*gate(f,934+i%9,988+i%19))
 exhale=np.sin((f-start)/17+i)*first;at_door=gate(f,602+i%6*3,634+i%5*4)*(1-gate(f,682+i%4*5,739+i%7*4));listen=gate(f,744+i%7*5,817+i%4*4)*(1-.65*gate(f,946,1003))+.8*at_door
 for b,axis,d in [('C_Spine',(0,1,0),first*((i%5-2)*1.3)+alarm*(i%3-1)*4),('C_Chest',(1,0,0),-.95*exhale-9*alarm),('C_Neck',(0,0,1),listen*(7 if i%2 else -9)),('C_Head',(0,0,1),listen*(12 if i%2 else -16)+alarm*(5 if i%3 else -6)),('C_Head',(1,0,0),-10*alarm+exhale*.25)]:
  rotate(sk,loop,'J_Bip_'+b,axis,d)
 for s in 'LR':
  arm,el,hand=['J_Bip_'+s+'_'+b for b in ('UpperArm','LowerArm','Hand')];side=1 if s=='L' else -1;p,_=fk(sk,loop,[hand])
  raised=((i+s.count('R'))%3==0);dz=22 if raised else 5
  goal=p[arm]+np.column_stack([side*(5+0*f)-(side*8 if raised else 0)*alarm,(7 if raised else 4)+3*np.sin(f/33+i)*first+alarm*(12 if raised else 4),-42+dz*alarm+(11 if raised else 2)*listen])
  ik(sk,loop,s,goal,np.array([side*17,-2,-31]),first*.92)
 save('RefugeShift'+str(i),{back.get(b,b):v for b,v in loop.items() if back.get(b,b) in source})
if __name__=='__main__':
 keeper();sleeve();visor_hand()
 for i in (1,6,8,11,15,17,20):refuge(i)
