"""Render pickups at their native sequence times with the cabinet and projector in frame."""
from pathlib import Path
import unreal as u
src=Path(__file__).with_name('story_pickups.py').read_text()
exec(src[:src.rindex('build()')])
base=CITY+'/SensualPrime/'
assert L.load_level(base+'L_TheRuby_SensualPrime')
seq=clone(base+'Edit/LS_SensualPrime',DEST+'/LS_ClubPractical')
for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack): seq.remove_track(tr)
for b in list(seq.get_spawnables()):
 if str(b.get_display_name()).startswith('Detail '): b.remove()
# The bar is a nested performance with its own cuts. Override its camera track in this copy.
for tr in seq.find_tracks_by_type(u.MovieSceneSubTrack):
 for section in tr.get_sections():
  child=section.get_sequence()
  if child and 'Ryder' in child.get_name():
   bar=clone(child.get_path_name(),DEST+'/LS_BarPerformance')
   for ct in bar.find_tracks_by_type(u.MovieSceneCameraCutTrack):bar.remove_track(ct)
   E.save_loaded_asset(bar,False);section.set_sequence(bar)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
rows=[
 ('bar_eyeline',2112,2156,(3956,1104,160),(3951,1100,159),(3910,985,149),(3910,985,151),48),
 ('bar_rim',2428,2452,(3937,1040,147),(3936,1038,146),(3901,998,130),(3901,998,130),43),
 ('hover',2781,2837,(2811,596,176),(2812,595,176),(2794,632,131),(2794,632,131),55),
 ('wet_floor',3535,3631,(2680,245,102),(2700,259,89),(2883,528,18),(2879,529,14),31),
 ('hand_stops',5780,5846,(2810,592,176),(2813,592,175),(2794,632,131),(2794,632,131),58),
 ('last_reflection',6943,6977,(2709,302,84),(2711,308,82),(2880,521,12),(2880,521,12),36)]
set_reflections(seq)
for name,lo,hi,*marks in rows:
 add_camera(seq,cuts,['Detail '+name,lo,hi,*marks])
 cfg=clone(base+'Edit/MRQ_SensualPrime1080',DEST+'/MRQ_Detail_'+name)
 o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
 o.output_directory=u.DirectoryPath(str(ROOT/'Pickups'/name))
 o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=6;o.output_frame_step=1;o.use_custom_playback_range=True;o.custom_start_frame=lo;o.custom_end_frame=hi
 E.save_loaded_asset(cfg,False)
E.save_loaded_asset(seq,False)
print('DETAILS READY')
