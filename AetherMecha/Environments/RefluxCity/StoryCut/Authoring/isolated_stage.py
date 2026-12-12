"""Keep map autoplay active for artists; use self-contained duplicate stages for new angles."""
from pathlib import Path
import unreal as u
src=Path(__file__).with_name('story_pickups.py').read_text()
exec(src[:src.rindex('build()')])
for n,level in [('Club','SensualPrime/L_TheRuby_SensualPrime'),('Office','AlOffice/L_TheRuby_ServiceCall'),('Hunt','SpyderTunnel/L_Ruby_Underworks')]:
 path=DEST+'/L_Pickup'+n
 if not E.does_asset_exist(path):
  assert L.load_level(CITY+'/'+level)
  assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),path)
 else:assert L.load_level(path)
 for a in A.get_all_level_actors():
  if isinstance(a,u.LevelSequenceActor) and a.playback_settings.auto_play:
   p=a.playback_settings;p.auto_play=False;a.modify();a.set_editor_property('playback_settings',p)
 assert L.save_current_level()
 if n=='Hunt':continue
 source=(CITY+'/SensualPrime/Edit/LS_SensualPrime') if n=='Club' else (CITY+'/AlOffice/Edit/LS_TheRuby_ServiceCall')
 seq=clone(source,DEST+'/LS_Story'+n+'Direct')
 for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):seq.remove_track(tr)
 for b in list(seq.get_spawnables()):
  if str(b.get_display_name()).startswith('Direct '):b.remove()
 cuts=seq.add_track(u.MovieSceneCameraCutTrack)
 rows=[
 ('among_dancers',6096,6292,(3198,369,158),(3070,422,153),(2789,609,151),(2787,609,151),32),
 ('chuck_phrase',715,1011,(5460,163,360),(5467,158,359),(5583,116,354),(5583,116,355),63),
 ('mic_breath',60,72,(5422,171,347),(5423,171,348),(5581,116,351),(5581,116,351),53),
 ] if n=='Club' else [('al_listens',657,669,(1602,194,161),(1602,194,161),(1538,323,122),(1538,323,122),32)]
 for name,lo,hi,*angles in rows:
  add_camera(seq,cuts,['Direct '+name,lo,hi,*angles])
  cfg=clone(CITY+('/SensualPrime/Edit/MRQ_SensualPrime1080' if n=='Club' else '/AlOffice/Edit/MRQ_ServiceCall1080'),DEST+'/MRQ_Direct_'+name)
  o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(ROOT/'Pickups'/('direct_'+name)));o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=6;o.output_frame_step=1;o.use_custom_playback_range=True;o.custom_start_frame=lo;o.custom_end_frame=hi
  E.save_loaded_asset(cfg,False)
 assert E.save_loaded_asset(seq,False)
print('ISOLATED STAGES READY')
