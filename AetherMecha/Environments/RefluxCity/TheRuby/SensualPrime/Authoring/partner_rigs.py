"""Read exact rest transforms for all resident bodies, including Lhaeira's native rig."""
import unreal as u,json
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(B+'/L_TheRuby_SensualPrime')
actors=list(u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors())
def row(t):return [*t.translation.to_tuple(),*t.rotation.to_tuple(),*t.scale3d.to_tuple()]
rigs={};cast={}
for a in actors:
 name=a.get_actor_label()
 if name.startswith('House image screen'):
  m=a.static_mesh_component
  for i in range(m.get_num_materials()):
   mi=m.get_material(i);print('SCREEN_SLOT',name,i,mi.get_path_name(),mi.get_base_material().get_name(),[(str(p),str(u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi,p))) for p in u.MaterialEditingLibrary.get_texture_parameter_names(mi.get_base_material())] if isinstance(mi,u.MaterialInstanceConstant) else '')
 if not (name.startswith('Floor dancer') or name=='Lhaeira | beyond the fire'):continue
 m=a.skeletal_mesh_component;sk=m.skeletal_mesh_asset;full=sk.get_path_name()
 key='Lhaeira' if 'Lhaeira' in name else ('House' if '/VRoid/' not in full else sk.get_name().removeprefix('SK_'))
 cast[name]={'key':key,'scale':a.get_actor_scale3d().x,'heading':a.get_actor_rotation().yaw,'mesh':full,'x':a.get_actor_location().x,'y':a.get_actor_location().y}
 if key in rigs:continue
 anim=m.get_editor_property('animation_data').anim_to_play or u.EditorAssetLibrary.load_asset(B+'/Cast/A_RedProjection')
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,0,u.AnimPoseEvaluationOptions());bones={}
 for i in range(m.get_num_bones()):
  n=m.get_bone_name(i);bones[str(n)]=[str(m.get_parent_bone(n)),row(u.AnimPoseExtensions.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.LOCAL)),row(u.AnimPoseExtensions.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.WORLD))]
 rigs[key]={'sk':sk.skeleton.get_path_name(),'bones':bones}
(S/'partner_rigs.json').write_text(json.dumps(rigs));(S/'floor_cast.json').write_text(json.dumps(cast))
