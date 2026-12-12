import unreal as u
from pathlib import Path
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';F=B+'/Grooms'
E=u.EditorAssetLibrary
path=F+'/LS_ForestHair_Preroll'
seq=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Edit/LS_OpeningDream',path)
track=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
sections=list(track.get_sections());forest=next(s for s in sections if s.get_end_frame()==1944)
for s in sections:
    if s!=forest: track.remove_section(s)
# Evaluate her authored approach and settle the solver before the editorial cut at frame 1848.
forest.set_start_frame(1800);seq.set_playback_start(1800);seq.set_playback_end(1852)
assert E.save_loaded_asset(seq,False)
path=F+'/MRQ_ForestPreroll'
p=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(F+'/MRQ_Closing',path)
o=p.find_setting_by_class(u.MoviePipelineOutputSetting)
o.custom_start_frame=1815;o.custom_end_frame=1852;o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/GroomEdition/ForestPreroll')
assert E.save_loaded_asset(p,False)
print('FOREST PREROLL READY')
