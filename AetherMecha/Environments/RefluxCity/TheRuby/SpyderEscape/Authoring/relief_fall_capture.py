"""Cache two distinct stock UE performances in the same bind space as the watch locomotion."""
from pathlib import Path
import unreal as u,json
D=Path(__file__).resolve().parents[1]/'Source/Relief'
ex=u.AnimPoseExtensions;opt=u.AnimPoseEvaluationOptions()
keys=list(json.loads((D/'VR_Mocap.json').read_text())['brace']['rest'])
for n,source in [('Near','MM_Death_Front_02'),('Far','MM_Death_Right_01')]:
 a=u.load_asset('/Game/Characters/Mannequins/Anims/Death/'+source);secs=a.get_play_length();frames=[]
 for i in range(round(secs*60)+1):
  pose=ex.get_anim_pose_at_time(a,min(i/60,secs),opt);sample={}
  for k in keys:
   x=ex.get_bone_pose(pose,k,u.AnimPoseSpaces.WORLD);sample[k]=[*x.translation.to_tuple(),*x.rotation.to_tuple()]
  frames.append(sample)
 (D/('Fall_'+n+'.json')).write_text(json.dumps(frames,separators=(',',':')))
 print('FALL',n,secs,[(i,frames[i]['pelvis'][:3],frames[i]['head'][:3]) for i in range(0,len(frames),12)])
print('EX47 SUCCESS')
