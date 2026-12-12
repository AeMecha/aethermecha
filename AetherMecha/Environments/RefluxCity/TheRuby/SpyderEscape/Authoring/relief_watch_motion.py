"""Retarget the contact captures, finish the fall at the wet floor, and export shot landmarks."""
import gzip,json,os
import numpy as np
from scipy.spatial.transform import Rotation as R
import relief_vroid_motion as common
from relief_cues import soldier,IMPACTS
D=common.D;t=common.t;frames=np.arange(len(t));num=len(t)
def curve(x):return common.ease(x)
def blend(a,b,h):return R.from_quat(common.mix(a.as_quat(),b.as_quat(),h))
def spread(r):return R.from_quat(np.broadcast_to(r.as_quat(),(num,4)))
def single_pose(d):return R.from_quat(d[3:7])
def vecrot(a,b):
 a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float);return common.toward(a,b)
def write(i):
 common.make('Watch',i,'ShiftWatch');file=D/('VR_Watch%d.json.gz'%i)
 dat=json.loads(gzip.open(file,'rt').read());sk=json.loads((D/'VR_ShiftWatch.json').read_text());bind={n:single_pose(v[2]) for n,v in sk.items()};pos={n:np.asarray(v[2][:3]) for n,v in sk.items()}
 ref=common.motions['brace']['rest'];bones={};child={}
 for dest,src in [('Hips','pelvis'),('Spine','spine_01'),('Chest','spine_03'),('UpperChest','spine_05'),('Neck','neck_01'),('Head','head')]:bones['J_Bip_C_'+dest]=src
 for side in 'LR':
  pref='J_Bip_'+side+'_';s='_'+side.lower()
  for n,src,nxt,sc in [('Shoulder','clavicle','UpperArm','upperarm'),('UpperArm','upperarm','LowerArm','lowerarm'),('LowerArm','lowerarm','Hand','hand'),('Hand','hand','Middle1','middle_01'),('UpperLeg','thigh','LowerLeg','calf'),('LowerLeg','calf','Foot','foot'),('Foot','foot','ToeBase','ball')]:
   bones[pref+n]=src+s;child[pref+n]=(pref+nxt,sc+s)
 tracks={n:np.broadcast_to(np.asarray(x),(num,10)).copy() for n,x in dat['tracks'].items()}
 orig={};updated={};centers={};scales={};ident=R.identity(num);zero=np.zeros((num,3))
 if i in IMPACTS:
  hit=IMPACTS[i];f=frames-hit;raw=json.loads((D/('Fall_'+('Near' if i==0 else 'Far')+'.json')).read_text())
  index=np.clip((f+1)*2.38,0,len(raw)-1.0001);nearest=index.astype(int);interp=index-nearest
  incoming=curve((f+1)/5);settle=curve((f-11)/21);delta=np.array([row['pelvis'][:3] for row in raw]);shift=delta[nearest]*(1-interp[:,None])+delta[nearest+1]*interp[:,None]-delta[0]
  yaw=(-11 if i==0 else 21);recline=R.from_euler('zyx',[yaw,(-12 if i==0 else 19),82 if i==0 else 88],degrees=True)
 for n,(parent,local,refv) in sk.items():
  tr=tracks.get(n,np.broadcast_to(local,(num,10)));pq=updated.get(parent,ident);parent_orig=orig.get(parent,ident);ps=scales.get(parent,np.ones(3));q=R.from_quat(tr[:,3:7]);ori=parent_orig*q;orig[n]=ori;out=pq*q
  loc=tr[:,:3].copy()
  if i in IMPACTS and n=='J_Bip_C_Hips':
   travel=np.column_stack((.41*shift[:,0],.31*shift[:,1]-31*settle,shift[:,2]*(1-settle)-81*settle))
   # The caught vest takes the body a short distance through the water on each pull.
   drag=12*curve((f-35)/9)+5*curve((f-54)/9)
   travel[:,0]+=drag*(.38 if i==0 else -.40);travel[:,1]+=drag
   loc+=pq.inv().apply(travel*incoming[:,None])/ps
  if i in IMPACTS and n in bones:
   src=bones[n];v=np.array([r[src] for r in raw]);capture=R.from_quat(common.mix(v[nearest,3:7],v[nearest+1,3:7],interp));align=R.identity()
   if n in child:
    nt,st=child[n];align=vecrot(pos[nt]-pos[n],np.array(ref[st][:3])-ref[src][:3])
   actual=capture*single_pose(ref[src]).inv()*align*bind[n]
   final=recline*bind[n];side=1 if '_L_' in n else -1;mirror=1 if i==0 else -1
   if n.endswith(('UpperArm','LowerArm','UpperLeg','LowerLeg','Foot','Hand')):
    branch=n.rsplit('_',1)[1];near=side==mirror
    directions={'UpperArm':(side*(22 if near else 17),6 if near else 12,-26),'LowerArm':(-side*(8 if near else 18),17 if near else 13,16 if near else 22),'UpperLeg':(side*(13 if near else 6),16 if near else 6,-42),'LowerLeg':(side*(4 if near else -3),-18 if near else -6,-39),'Foot':(0,16,-3),'Hand':(-side*3,8,3)}
    final=recline*vecrot(pos[child[n][0]]-pos[n],directions[branch])*bind[n]
   if n.endswith(('_Neck','_Head')):final=recline*R.from_euler('z',-18*mirror,degrees=True)*bind[n]
   final=spread(final)
   if n.endswith(('_UpperChest','_Head','_LowerArm')):
    pulse=np.sin((f-36)*.31)*np.exp(-np.maximum(f-32,0)/24)*curve((f-32)/8)
    final=R.from_euler('y',(pulse*(3 if 'Arm' in n else 1.85))[:,None],degrees=True)*final
   if n=='J_Bip_L_LowerArm':
    brace=curve((f-19)/13)*(1-curve((f-45)/13))
    final=R.from_euler('x',(12*brace)[:,None],degrees=True)*final
   out=blend(ori,blend(actual,final,settle),incoming)
  updated[n]=out;scales[n]=ps*np.array(local[7:]);centers[n]=centers.get(parent,zero)+pq.apply(loc*ps)
  if n in tracks:tracks[n]=np.column_stack([loc,(pq.inv()*out).as_quat(),tr[:,7:]])
 correction=np.zeros(num)
 if i in IMPACTS:
  clearance={'J_Bip_C_Hips':12,'J_Bip_C_Chest':13,'J_Bip_C_Head':12}
  for side in 'LR':
   for n,z in [('Foot',7.5),('ToeBase',3),('Hand',3),('LowerLeg',5),('LowerArm',4),('UpperArm',5)]:clearance['J_Bip_'+side+'_'+n]=z
  minz=np.min([centers[n][:,2]-z for n,z in clearance.items()],axis=0)
  correction=np.maximum(-minz,0)*curve((frames-IMPACTS[i]+2)/7)
  root=next(n for n,vs in sk.items() if vs[0]=='None');tracks[root][:,2]+=correction
  for v in centers.values():v[:,2]+=correction
  for n,v in tracks.items():
   v=v.round(7);dat['tracks'][n]=(v[:1] if np.allclose(v,v[:1],atol=1e-6) else v).tolist()
  with gzip.open(file,'wt',compresslevel=2) as out:json.dump(dat,out,separators=(',',':'))
 yaw=R.from_euler('z',174+i*2,degrees=True);world=np.array([soldier(i,tt) for tt in t])
 names={'chest':'J_Bip_C_UpperChest','head':'J_Bip_C_Head','eye':'J_Adj_L_FaceEye','shoulder':'J_Bip_R_UpperArm','palm':'J_Bip_R_Hand','hip':'J_Bip_C_Hips','heel':'J_Bip_L_Foot'}
 marks={n:(world+yaw.apply(centers[k])).round(2).tolist() for n,k in names.items()}
 (D/('WatchMarks%d.json'%i)).write_text(json.dumps(marks,separators=(',',':')))
if __name__=="__main__":
 for i in (range(2) if os.getenv("BREACH_PICKUPS") else range(6)):write(i)

