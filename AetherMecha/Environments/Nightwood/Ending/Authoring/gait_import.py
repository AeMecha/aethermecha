"""Bake the revised bone tracks, then measure their compressed Unreal-space foot contacts."""
from pathlib import Path
import sys,struct
sys.path.insert(0,str(Path(__file__).parent))
from build_assets import *
from geography import N
animation()
anim=load(B+'/Performance/A_Lhaeira_Littoral')
api=u.AnimPoseExtensions;opts=u.AnimPoseEvaluationOptions()
bones=['J_Bip_'+side+'_'+part for side in ['L','R'] for part in ['LowerLeg','Foot','ToeBase']]
with (ROOT/'Source/shore_foot_poses.bin').open('wb') as out:
 for f in range(N):
  pose=api.get_anim_pose_at_time(anim,f/24,opts)
  for name in bones:
   b=api.get_bone_pose(pose,name,u.AnimPoseSpaces.WORLD);p=b.translation;q=b.rotation;s=b.scale3d
   out.write(struct.pack('<10f',p.x,p.y,p.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z))
print('BAREFOOT_GAIT_BAKED')
