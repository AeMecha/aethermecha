from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Edit'
E=u.EditorAssetLibrary
final=E.load_asset(B+'/MRQ_Opening_Final')
def lossless(cfg):
 for s in cfg.get_all_settings():
  if isinstance(s,u.MoviePipelineImageSequenceOutput_JPG):cfg.remove_setting(s)
 cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
lossless(final);E.save_loaded_asset(final,False)
path=B+'/MRQ_Opening_CityStill'
cfg=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/MRQ_Opening_Final',path)
lossless(cfg)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.use_custom_playback_range=True;o.custom_start_frame=1680;o.custom_end_frame=1681
o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/StationAir/FramesCityStill')
E.save_loaded_asset(cfg,False);print('DREAM_FINAL_STOCK')


path=B+'/MRQ_Opening_CityTitle'
titled=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/MRQ_Opening_CityStill',path)
o=titled.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/StationAir/FramesCityTitle');E.save_loaded_asset(titled,False)
