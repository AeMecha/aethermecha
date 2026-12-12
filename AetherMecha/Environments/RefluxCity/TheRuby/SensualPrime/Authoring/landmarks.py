import unreal as u,json
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';tl=json.loads((S/'timeline.json').read_text())
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby');A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.EditorAssetLibrary
cast={a.get_actor_label():a for a in A.get_all_level_actors()}
def coords(tx):return [*tx.translation.to_tuple(),*tx.rotation.to_tuple(),*tx.scale3d.to_tuple()]
for who,label in [('DJ','DJ - house resident'),('Jay','Jay - projector technician')]:
 a=cast[label];m=a.skeletal_mesh_component;anim=m.get_editor_property('animation_data').anim_to_play;d=anim.get_play_length();t=(tl['climax']/24)%d if who=='Jay' else 0.
 p=u.AnimPoseExtensions.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions())
 bones={};ext=u.AnimPoseExtensions
 for i in range(m.get_num_bones()):
  n=m.get_bone_name(i);bones[str(n)]=[str(m.get_parent_bone(n)),coords(ext.get_ref_bone_pose(p,n,u.AnimPoseSpaces.LOCAL)),coords(ext.get_ref_bone_pose(p,n,u.AnimPoseSpaces.WORLD)),coords(ext.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL)),coords(ext.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD))]
 (S/(who+'_rig.json')).write_text(json.dumps({'a':coords(a.get_actor_transform()),'t':t,'duration':d,'bones':bones}))
 print('RIG',who,len(bones),d,t)
for who in ['Hologram - Unit 04','DJ - house resident','Jay - projector technician']:
 a=cast[who];print('VIEW',who,a.get_actor_rotation(),a.skeletal_mesh_component.get_relative_transform())
