"""Measure horizontal limb clearance for the returning club grooves and kick phrases."""
import json,math,unreal as u
from pathlib import Path
s=Path(__file__).resolve().parents[1]/'Source'
rigs=json.loads((s/'partner_rigs.json').read_text());out={}
for name in [*json.loads((s/'reach.json').read_text()),*json.loads((s/'kick_reach.json').read_text())]:
 rig=name.split('_')[-2];bones=[n for n in rigs[rig]['bones'] if any(k in n for k in ('Finger','Little','Index','Thumb','Hand','Toe','Foot','Forearm','LowerArm','Middle','Ring'))]
 motion=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/'+name);r=0.
 for f in range(0,209,2):
  pose=u.AnimPoseExtensions.get_anim_pose_at_time(motion,f/24.,u.AnimPoseEvaluationOptions())
  for n in bones:
   p=u.AnimPoseExtensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD).translation
   r=max(r,math.hypot(p.x,p.y))
 out[name]=round(r+6.,2)
(s/'original_dance_radii.json').write_text(json.dumps(out,indent=2))
