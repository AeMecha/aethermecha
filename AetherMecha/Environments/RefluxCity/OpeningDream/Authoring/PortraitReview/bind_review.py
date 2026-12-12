import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';F=B+'/PortraitReview'
E=u.EditorAssetLibrary;ls=u.get_editor_subsystem(u.LevelEditorSubsystem);us=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ls.load_level(B+'/L_OpeningDream')
src=u.load_asset(B+'/Edit/LS_OpeningDream');world=us.get_editor_world()
labels={}
for binding in src.get_bindings():
    if binding.get_parent().is_valid():continue
    objects=src.locate_bound_objects(binding,world)
    if len(objects)==1 and isinstance(objects[0],u.Actor):labels[str(binding.get_id())]=objects[0].get_actor_label()
assert ls.load_level(F+'/L_PortraitReview');world=us.get_editor_world()
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
path=F+'/LS_PortraitReview'
seq=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Edit/LS_OpeningDream',path)
cuts=[s for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections()]
for old in list(seq.get_bindings()):
    if old.get_parent().is_valid() or seq.locate_bound_objects(old,world):continue
    label=labels.get(str(old.get_id()),str(old.get_name()))
    actor=actors[label];new=seq.add_possessable(actor)
    affected=[s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(old).export_text()]
    old.move_binding_contents(new)
    for s in affected:s.set_camera_binding_id(seq.get_binding_id(new))
    old.remove()
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
assert E.save_loaded_asset(seq,False)
print('PORTRAIT CAMERAS BOUND',len(seq.get_bindings()),len(cuts))
