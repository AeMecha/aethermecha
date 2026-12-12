import json,unreal as u
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'Source/Relief'
ex=u.AnimPoseExtensions
d={}
for nm,clip in [('jog','Unarmed/Jog/MF_Unarmed_Jog_Fwd'),('stand','Unarmed/MM_Unarmed_Idle'),('guard','Rifle/MF_Rifle_Idle_ADS'),('withdraw','Rifle/Walk/MF_Rifle_Walk_Bwd')]:
 path='/Game/Characters/Mannequins/Anims/'+clip
 if not u.EditorAssetLibrary.does_asset_exist(path):continue
 a=u.load_asset(path);rows=[];N=32
 for i in range(N+1):
  p=ex.get_anim_pose_at_time(a,i/N*a.get_play_length(),u.AnimPoseEvaluationOptions());vals={}
  for n in ['pelvis','spine_01','spine_03','spine_05','neck_01','head']+[b+'_'+s for s in 'lr' for b in ('upperarm','lowerarm','hand','thigh','calf','foot','ball','index_01','index_02','middle_01')]:
   t=ex.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD);vals[n]=[*t.translation.to_tuple(),*t.rotation.to_tuple()]
  rows.append(vals)
 d[nm]={'duration':a.get_play_length(),'samples':rows}
(folder/'MotionReference.json').write_text(json.dumps(d));print('EX47 SUCCESS')
