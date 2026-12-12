"""Read the actual resident proportions and rifle-hand landmarks from Unreal."""
import unreal as u,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';D.mkdir(exist_ok=True)
A=u.get_editor_subsystem(u.EditorActorSubsystem);T=u.AssetToolsHelpers.get_asset_tools()
C='/Game/AetherMecha/Characters/TheRuby/AnimeCast/'
def vals(t):return [*t.translation.to_tuple(),*t.rotation.to_tuple(),*t.scale3d.to_tuple()]
for n,path in [('Harlan',C+'Miners/SK_Ruby_Miner_Harlan'),('Inez',C+'SK_Ruby_Inez'),('Vale',C+'SK_Ruby_Vale'),('Ivo',C+'Miners/SK_Ruby_Miner_Ivo')]:
 mesh=u.load_asset(path);assert mesh,path
 a=A.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector());c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh)
 fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton
 an=T.create_asset('A_Breach_'+n,'/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Performance',u.AnimSequence,fac) or u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Performance/A_Breach_'+n)
 p=u.AnimPoseExtensions.get_anim_pose_at_time(an,0.,u.AnimPoseEvaluationOptions());ex=u.AnimPoseExtensions
 bones={str(b):[str(c.get_parent_bone(b)),vals(ex.get_ref_bone_pose(p,b,u.AnimPoseSpaces.LOCAL)),vals(ex.get_ref_bone_pose(p,b,u.AnimPoseSpaces.WORLD))] for b in [c.get_bone_name(i) for i in range(c.get_num_bones())]}
 (D/(n+'.json')).write_text(json.dumps(bones));print('RESIDENT',n,list(bones)[:18],mesh.skeleton.get_name(),[str(x) for x in c.get_material_slot_names()][:12]);A.destroy_actor(a)
p=u.AnimPoseExtensions.get_anim_pose_at_time(u.load_asset('/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS'),0.,u.AnimPoseEvaluationOptions())
for n in ('hand_r','hand_l','ik_hand_gun','head','foot_l'):
 print('SOCKET',n,vals(u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD)))
print('EX47 SUCCESS')
