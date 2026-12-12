"""Use the office's approved camera, including its near-plane and exposure overrides."""
import unreal as u
B='/Game/AetherMecha/Cinematics/RefluxCity/'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(B+'AlOffice/L_TheRuby_ServiceCall')
seq=u.load_asset(B+'StoryCut/LS_StoryOfficeDirect')
actor=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.CineCameraActor) and 'Al asks for the reboot' in a.get_actor_label())
bind=next(b for b in seq.get_bindings() if str(b.get_display_name())==actor.get_actor_label())
for tr in bind.get_tracks():
 for sec in tr.get_sections():
  if sec.has_end_frame() and sec.get_end_frame()<=658 and sec.get_end_frame()>501:sec.set_end_frame(670)
for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):
 for sec in tr.get_sections():sec.set_camera_binding_id(seq.get_binding_id(bind))
assert u.EditorAssetLibrary.save_loaded_asset(seq,False)
print('AL OPTICS READY',actor.get_actor_label())
