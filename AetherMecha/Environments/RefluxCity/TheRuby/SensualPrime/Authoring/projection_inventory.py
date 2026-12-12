from pathlib import Path
import unreal as u,json,gzip
D=Path(__file__).resolve().parents[1]/'Source/HouseMotion'
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/L_TheRuby_SensualPrime')
actor=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='House choreography - soundtrack beat grid')
inventory={}
for entry in actor.get_editor_property('cast'):
 a=entry.get_editor_property('performer');anim=entry.get_editor_property('loop')
 if not a or not anim or not a.get_actor_label().startswith('Hologram - Unit'):continue
 m=a.skeletal_mesh_component.skeletal_mesh_asset
 rig=m.get_name().removeprefix('SK_');rig='House' if 'Bram' in rig else rig
 print('PROJECTION_SOURCE',a.get_actor_label(),anim.get_path_name(),m.get_path_name(),rig,anim.get_play_length())
 inventory[a.get_actor_label()]={'asset':anim.get_path_name(),'rig':rig,'seconds':anim.get_play_length()}
 n=round(anim.get_play_length()*24)+1;tracks={}
 for f in range(n):
  pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,f/24.,u.AnimPoseEvaluationOptions())
  for i in range(a.skeletal_mesh_component.get_num_bones()):
   bone=a.skeletal_mesh_component.get_bone_name(i)
   if not str(bone).startswith('J_Bip_') and str(bone) not in ('Root','Position','Armature'):continue
   v=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.LOCAL)
   tracks.setdefault(str(bone),[]).append([*v.translation.to_tuple(),*v.rotation.to_tuple(),*v.scale3d.to_tuple()])
 with gzip.open(D/(a.get_actor_label()[-2:]+'_original.json.gz'),'wt') as file:json.dump({'N':n,'tracks':tracks},file,separators=(',',':'))
(D/'hologram_inventory.json').write_text(json.dumps(inventory,indent=2))
assert len(inventory)==4,inventory
