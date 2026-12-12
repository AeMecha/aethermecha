import unreal as u
E=u.EditorAssetLibrary
for p in ['/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/Bar/A_Miner_Bar_Listening','/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/Bar/A_Miner_Bar_CounterLean','/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/A_BarPatron','/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/A_ChuckWalk']:
 a=u.load_asset(p);pose=u.AnimPoseExtensions.get_anim_pose_at_time(a,1.,u.AnimPoseEvaluationOptions());bones=u.AnimPoseExtensions.get_bone_names(pose)
 print('PLATFORM_CAST',p,a.get_editor_property('skeleton').get_name(),[(str(n),round(u.AnimPoseExtensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD).translation.z)) for n in bones if any(key in str(n).lower() for key in ['foot','calf','thigh','pelvis','head']) and 'end' not in str(n).lower()])

