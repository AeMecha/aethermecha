"""Sample movement already licensed with the project, in component space for retargeting."""
import unreal as u, json, gzip
from pathlib import Path
s=Path(__file__).resolve().parents[1]/'Source'
U='/Game/Characters/Mannequins/Anims/Unarmed/'
D='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/HairSample/Dances/'
clips={'walk':U+'Walk/MF_Unarmed_Walk_Fwd','idle':U+'MM_Idle','cool':D+'A_m_dancing_cool0','groove':D+'A_m_dancing_cool1','lyric':D+'A_f_dancing_affective0'}
lib=u.AnimPoseExtensions
opts=u.AnimPoseEvaluationOptions()
def pack(tr):
 p,q=tr.translation,tr.rotation
 return [round(float(v),7) for v in (p.x,p.y,p.z,q.x,q.y,q.z,q.w)]
maps={'hips':'pelvis','spine':'spine_02','chest':'spine_05','neck':'neck_01','head':'head'}
vmap={'hips':'J_Bip_C_Hips','spine':'J_Bip_C_Spine','chest':'J_Bip_C_Chest','neck':'J_Bip_C_Neck','head':'J_Bip_C_Head'}
for side in 'LR':
 for name,m,v in [('shoulder','clavicle','Shoulder'),('arm','upperarm','UpperArm'),('elbow','lowerarm','LowerArm'),('hand','hand','Hand'),('thigh','thigh','UpperLeg'),('knee','calf','LowerLeg'),('foot','foot','Foot'),('toe','ball','ToeBase'),('knuckle','middle_01','Middle1'),('index','index_01','Index1'),('little','pinky_01','Little1')]:
  maps[side+name]=m+'_'+side.lower();vmap[side+name]='J_Bip_'+side+'_'+v
out={}
for key,path in clips.items():
 seq=u.load_asset(path);assert seq,path
 names=maps if key in ('walk','idle') else vmap
 dur=seq.get_play_length();n=max(2,round(dur*30)+1);poses=[];ref={}
 for i in range(n):
  pose=lib.get_anim_pose_at_time(seq,dur*i/(n-1),opts)
  if i==0:ref={k:pack(lib.get_ref_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD)) for k,bone in names.items()}
  poses.append([pack(lib.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD)) for bone in names.values()])
 out[key]=dict(names=list(names),reference=ref,frames=poses,duration=dur)
 print('DONOR',key,n,dur)
with gzip.open(s/'performance_sources.json.gz','wt') as dest:json.dump(out,dest,separators=(',',':'))
