"""Fit the project keeper uniform and acting rig to the three gate staff."""
from pathlib import Path
import sys,unreal as u
D=Path(__file__).resolve().parents[1]/'Source';sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import load,save,B,E
P=B+'/BeneathTheNeon';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);U=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert L.load_level(P+'/L_BeneathTheNeon')
seq=load(P+'/LS_BeneathTheNeon');world=U.get_editor_world();folder='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
rig=load(folder+'SK_LockNine_Watch');clip=load(P+'/A_Sample3AtBench');assert rig.skeleton==clip.get_editor_property('skeleton')
keepers=[a for a in A.get_all_level_actors() if isinstance(a,u.SkeletalMeshActor) and a.get_actor_label().startswith('gate / Sample')]
assert len(keepers)==3,len(keepers)
for i,actor in enumerate(keepers):
 binding=next(b for b in seq.get_bindings() if actor in seq.locate_bound_objects(b,world))
 actor.skeletal_mesh_component.set_skeletal_mesh_asset(rig)
 sec=binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0];params=sec.params;params.animation=clip;params.first_loop_start_frame_offset=u.FrameNumber(24000*(1+3*i));sec.params=params
 # Preserve the observers' sight lines underneath the uniform.
 actor.skeletal_mesh_component.set_animation(clip)
base=P+'/MRQ_Neon';cfg=load(base+'Gate') if E.does_asset_exist(base+'Gate') else E.duplicate_asset(base+'Master',base+'Gate')
dst=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dst.output_directory=u.DirectoryPath(str(D.parent/'Frames/Gate'));dst.use_custom_playback_range=True;dst.custom_start_frame=3084;dst.custom_end_frame=3218;save(cfg)
save(seq);assert L.save_current_level();print('GATE STAFF READY')
