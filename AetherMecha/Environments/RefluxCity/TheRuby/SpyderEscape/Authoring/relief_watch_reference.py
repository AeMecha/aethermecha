"""Read the male VRoid's own bind pose, including the facial morph names."""
import unreal as u, json
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief'
mesh=u.load_asset('/Game/AetherMecha/Characters/Ryder/SK_Ryder')
an=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/Performance/A_Ryder_AzureCloud')
A=u.get_editor_subsystem(u.EditorActorSubsystem);o=A.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector());c=o.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh)
ex=u.AnimPoseExtensions;pose=ex.get_anim_pose_at_time(an,0.,u.AnimPoseEvaluationOptions())
def vals(x):return [*x.translation.to_tuple(),*x.rotation.to_tuple(),*x.scale3d.to_tuple()]
data={}
for i in range(c.get_num_bones()):
 n=c.get_bone_name(i);data[str(n)]=[str(c.get_parent_bone(n)),vals(ex.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.LOCAL)),vals(ex.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.WORLD))]
(D/'VR_ShiftWatch.json').write_text(json.dumps(data))
print('WATCHREF', [(k,data[k][2][:3]) for k in ['J_Bip_C_Head','J_Bip_C_Hips','J_Adj_L_FaceEye','J_Bip_R_UpperArm']],list(map(str,mesh.get_all_morph_target_names()))[:90])
print('SLOTS',[(str(m.material_slot_name),m.material_interface.get_name()) for m in mesh.materials])
A.destroy_actor(o);print('EX47 SUCCESS')

