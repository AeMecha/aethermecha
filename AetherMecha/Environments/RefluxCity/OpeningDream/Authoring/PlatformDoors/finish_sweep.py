"""Frame the open walking lane from clear of the overhead gallery braces."""
from pathlib import Path
import unreal as u
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ed=u.LevelSequenceEditorBlueprintLibrary
v=u.Vector
E=u.EditorAssetLibrary
label='03d | The lantern sweep'
def open_cut(name):
    folder=base+'/'+name
    assert level.load_level(folder+'/L_OpeningDream_'+name)
    seq=u.load_asset(folder+'/LS_OpeningDream_'+name)
    cam=next(a for a in actors.get_all_level_actors() if a.get_actor_label()==label)
    assert ed.open_level_sequence(seq)
    return seq,cam
sources={}
seq,cam=open_cut('CloudUpdraft')
for f in range(890,968):
    ed.set_current_time(f)
    at=cam.get_actor_location()
    subj=at+cam.get_actor_forward_vector()*620
    # Hold a little space on the stair side of the walking mech.
    new=at+v(-35,17,9)
    aim=subj+v(-151,0,0)
    rot=u.MathLibrary.find_look_at_rotation(new,aim)
    sources[f]=(*new.to_tuple(),cam.get_actor_rotation().roll,rot.pitch,rot.yaw)
ed.close_level_sequence()
seq,cam=open_cut('PlatformDoors')
w=worlds.get_editor_world()
b=next(b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,w))
channels=next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)).get_sections()[0].get_all_channels()
for index,ch in enumerate(channels[:6]):
    for k in list(ch.get_keys()):
        if 890<=k.get_time().frame_number.value<968:ch.remove_key(k)
    for f,params in sources.items():
        ch.add_key(u.FrameNumber(f),params[index],interpolation=u.MovieSceneKeyInterpolation.LINEAR)
ed.close_level_sequence()
assert E.save_loaded_asset(seq,False)
path=base+'/PlatformDoors/MRQ_Sweep'
cfg=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(base+'/PlatformDoors/MRQ_Loader',path)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.custom_start_frame=891;o.custom_end_frame=966
o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/PlatformDoors/Sweep')
assert E.save_loaded_asset(cfg,False)
print('OPEN AISLE SWEEP READY')
