"""Sample the evaluated, imported still poses used for the fallen keepers."""
import unreal as u,json
from pathlib import Path
out=[]
for i in range(6):
 an=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/A_Rail_Still'+str(i));pose=u.AnimPoseExtensions.get_anim_pose_at_time(an,0,u.AnimPoseEvaluationOptions())
 names=set(map(str,u.AnimPoseExtensions.get_bone_names(pose)));data={}
 for tag,suffix in [('C','Hips Spine Chest UpperChest Neck Head'),('L','Shoulder UpperArm LowerArm Hand UpperLeg LowerLeg Foot ToeBase Middle1 Middle3'),('R','Shoulder UpperArm LowerArm Hand UpperLeg LowerLeg Foot ToeBase Middle1 Middle3')]:
  for name,backup in zip(suffix.split(),('Pelvis Spine Spine1 Spine2 Neck Head' if tag=='C' else 'Clavicle UpperArm Forearm Hand Thigh Calf Foot Toe0 Finger2 Finger22').split()):
   n='J_Bip_'+tag+'_'+name
   src=n if n in names else 'Bip01-'+('' if tag=='C' else tag+'-')+backup
   assert src in names,src
   xf=u.AnimPoseExtensions.get_bone_pose(pose,src,u.AnimPoseSpaces.WORLD);data[tag+'_'+name]=list(xf.translation.to_tuple())
 out.append(data)
(Path(__file__).resolve().parents[1]/'Source/Relief/FallenThermalPoses.json').write_text(json.dumps(out))
print('EX47 SUCCESS')
