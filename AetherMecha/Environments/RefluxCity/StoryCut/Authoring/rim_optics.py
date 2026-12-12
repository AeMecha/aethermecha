"""Track the rim in the last second of the bar shot using the tumbler's measured path."""
from pathlib import Path
import unreal as u
src=Path(__file__).with_name('story_pickups.py').read_text()
exec(src[:src.rindex('build()')])
assert L.load_level(CITY+'/SensualPrime/L_TheRuby_SensualPrime')
seq=E.load_asset(DEST+'/LS_ClubPractical')
cuts=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
for s in cuts.get_sections():
 if 2420<s.get_start_frame()<2452:cuts.remove_section(s)
for b in seq.get_spawnables():
 if str(b.get_display_name()) in ('Detail bar_rim','Rim in focus'):b.remove()
add_camera(seq,cuts,('Rim in focus',2428,2452,(3934,1074,150),(3929,1071,152),(3894.5,1032.5,136.0),(3894.5,1032.5,139.6),63))
assert E.save_loaded_asset(seq,False)
