"""Acknowledge the civilian first, then look along her exit while the guiding hand releases."""
from pathlib import Path
import json,math,unreal as u
here=Path(__file__).resolve().parent
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
E=u.EditorAssetLibrary
base=E.load_asset(D+'A_Rail_KeeperTerror');path=D+'A_SoloKeeperPassage'
take=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(D+'A_Rail_KeeperTerror',path)
sk=json.loads((here.parent/'Source/Relief/VR_ShiftWatch.json').read_text())
def ease(f,a,b):
 t=min(1.,max(0.,(f-a)/(b-a)));return t*t*(3-2*t)
def inverse(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
bones=['J_Bip_C_Neck','J_Bip_C_Head','J_Adj_L_FaceEye','J_Adj_R_FaceEye']
keys={n:([],[],[]) for n in bones}
for f in range(721):
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(base,f/24,u.AnimPoseEvaluationOptions())
 for bone in bones:
  eye=bone.startswith('J_Adj');lead=2 if eye else 0
  tr=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.LOCAL)
  glance=ease(f+lead,130,147)*(1-ease(f+lead,152,172));route=ease(f+lead,151,175)*(1-ease(f,184,202))
  share=.32 if 'Neck' in bone else .68 if 'Head' in bone else .26
  # In this rig the face looks along component Y. A negative rotation about X lowers the gaze.
  turn=u.Rotator(roll=share*(14.*glance+3.*route),yaw=share*(4.*glance-11.*route)).quaternion()
  bind=u.Quat(*sk[bone][2][3:7]);local=tr.rotation*(inverse(bind)*turn*bind)
  for bucket,value in zip(keys[bone],(tr.translation,local,tr.scale3d)):bucket.append(value)
c=take.controller;c.open_bracket('Watch the civilian clear the line',False)
for bone,(pos,rot,scale) in keys.items():
 assert c.set_bone_track_keys(bone,pos,rot,scale,False),bone
c.close_bracket(False);assert E.save_loaded_asset(take,False)
print('EX47 SUCCESS')

