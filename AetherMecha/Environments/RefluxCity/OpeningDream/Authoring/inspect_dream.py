from pathlib import Path
import unreal as u,json
s=Path(__file__).resolve().parents[1]/'Source'
mesh=u.load_asset('/Game/AetherMecha/Characters/Jay/PreAetherMecha/SK_Jay_Pre_AetherMecha')
a=u.load_asset('/Game/AetherMecha/Environments/BeachNight/Performances/A_Jay_Beach')
pose=u.AnimPoseExtensions.get_anim_pose_at_time(a,0.,u.AnimPoseEvaluationOptions())
c=u.SkeletalMeshComponent();c.set_skeletal_mesh_asset(mesh)
def xf(v):return [*v.translation.to_tuple(),*v.rotation.to_tuple(),*v.scale3d.to_tuple()]
ext=u.AnimPoseExtensions;d={}
for i in range(c.get_num_bones()):
 n=c.get_bone_name(i);d[str(n)]=[str(c.get_parent_bone(n)),xf(ext.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.LOCAL)),xf(ext.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.WORLD))]
(s/'Jay_bind.json').write_text(json.dumps(d))
(s/'Jay_morphs.json').write_text(json.dumps(list(map(str,mesh.get_all_morph_target_names()))))
for path in ['/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Meshes/SM_DT_Tram','/Game/AetherMecha/Environments/BeachNight/Meshes/SK_Jay_BeachPortrait']:
 m=u.load_asset(path);print('DREAM_SOURCE',path,m.get_bounding_box())

