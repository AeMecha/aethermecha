"""Use the same portrait framing as the previous angle and an in-focus eye plane."""
from pathlib import Path
import json,unreal as u
src=Path(__file__).with_name('story_pickups.py').read_text()
exec(src[:src.rindex('build()')])
base=CITY+'/SpyderTunnel'
assert L.load_level(base+'/L_Ruby_Underworks')
seq=E.load_asset(DEST+'/LS_RecognitionHold')
for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):seq.remove_track(tr)
route=json.loads((ROOT.parent/'TheRuby/SpyderTunnel/Source/RecognitionRoute.json').read_text())
xy=route[86][:2];x,y=xy
for b in list(seq.get_spawnables()):
 if str(b.get_display_name())=='Spyder holds his breath':b.remove()
tr=seq.add_track(u.MovieSceneCameraCutTrack)
add_camera(seq,tr,('Spyder holds his breath',1180,1224,(x-20,y-121,151),(x-18,y-120,151),(x,y,149.8),(x,y,149.8),64))
assert E.save_loaded_asset(seq,False)
print('RECOGNITION PORTRAIT READY')
