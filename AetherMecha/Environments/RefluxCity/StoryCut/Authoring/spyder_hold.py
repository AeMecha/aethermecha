"""Carry the actual recognition performance through the two former cutaways."""
from pathlib import Path
import unreal as u
E=u.EditorAssetLibrary
base='/Game/AetherMecha/Cinematics/RefluxCity/'
dest=base+'StoryCut/'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base+'SpyderTunnel/L_Ruby_Underworks')
def clone(src,name):
    p=dest+name
    return E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(base+'SpyderTunnel/Edit/'+src,p)
seq=clone('LS_Spyder_Underworks','LS_RecognitionHold')
track=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
end=494+730
for s in track.get_sections():
    if s.get_start_frame() in (494+686,494+715): track.remove_section(s)
    if s.get_start_frame()==494+570: s.set_end_frame(end)
for b in seq.get_bindings():
    for tr in b.get_tracks():
        for s in tr.get_sections():
            if s.has_start_frame() and s.has_end_frame() and s.get_start_frame()==494+570 and s.get_end_frame()==494+686:
                s.set_end_frame(end)
assert E.save_loaded_asset(seq,False)
cfg=clone('MRQ_Underworks1080','MRQ_RecognitionHold')
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.output_directory=u.DirectoryPath(str(Path(__file__).resolve().parents[1]/'Pickups/Recognition'))
o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=6
o.use_custom_playback_range=True;o.custom_start_frame=1180;o.custom_end_frame=1224;o.output_frame_step=1
assert E.save_loaded_asset(cfg,False)
print('RECOGNITION HOLD READY')
