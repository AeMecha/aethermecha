"""Use the same root unit scale in the FBX performance as in the skinned model."""
import unreal as u
asset=u.EditorAssetLibrary.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/A_Chuck_OnMic')
p=u.AnimPoseExtensions.get_anim_pose_at_time(asset,0,u.AnimPoseEvaluationOptions())
root=u.AnimPoseExtensions.get_ref_bone_pose(p,'Root',u.AnimPoseSpaces.LOCAL)
con=asset.controller;con.open_bracket('Match the VRM skeletal reference basis',False)
assert con.set_bone_track_keys('Root',[root.translation],[root.rotation],[root.scale3d],False)
con.close_bracket(False)
assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
p=u.AnimPoseExtensions.get_anim_pose_at_time(asset,9,u.AnimPoseEvaluationOptions())
head=u.AnimPoseExtensions.get_bone_pose(p,'J_Bip_C_Head',u.AnimPoseSpaces.WORLD)
print('REAL_HEIGHT',head.translation,head.scale3d);assert 141<head.translation.z<168
