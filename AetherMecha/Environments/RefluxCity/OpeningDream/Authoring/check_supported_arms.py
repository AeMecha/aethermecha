"""Sample both wrists from the cooked animation data over all seven camera shots."""
from pathlib import Path
import unreal as u,os,math,json
S=Path(__file__).resolve().parents[1]/'Source'
v=os.environ.get('JAY_ARM_VERSION','v3')
anim=u.load_asset('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance/A_Jay_Above_Reflux_'+v)
o=u.AnimPoseEvaluationOptions();o.set_editor_property('evaluation_type',u.AnimDataEvalType.COMPRESSED)
ext=u.AnimPoseExtensions;report={}
for side in ['L','R']:
 previous=None;speed=None;peak_speed=0;peak_acc=0;positions=[]
 for frame in range(1800):
  pose=ext.get_anim_pose_at_time(anim,frame/24.,o)
  point=ext.get_bone_pose(pose,'J_Bip_'+side+'_Hand',u.AnimPoseSpaces.WORLD).translation
  xyz=point.to_tuple();positions.append(xyz)
  if previous:
   delta=[a-b for a,b in zip(xyz,previous)]
   peak_speed=max(peak_speed,math.hypot(*delta))
   if speed:peak_acc=max(peak_acc,math.hypot(*(a-b for a,b in zip(delta,speed))))
   speed=delta
  previous=xyz
 report[side]={'peak_frame_cm':peak_speed,'peak_second_difference_cm':peak_acc,'range_cm':[round(max(q)-min(q),4) for q in zip(*positions)]}
(S/('arm_check_'+v+'.json')).write_text(json.dumps(report,indent=2));print('ARMS_CHECKED',report)

